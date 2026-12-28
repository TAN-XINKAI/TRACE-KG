# From incoming edges to a patient prediction

[Documentation](README.md) · [Cohort inputs](FIELDS.md) · [Comparison design](ABLATIONS.md)

![Graph preprocessing, clinical query and multimodal prediction](../assets/architecture.png)

*TOR runs once per cohort bank. ACE scores the cached groups for each visit. The classifier also receives the original clinical and imaging features.*

## Inputs and task

For one visit, predict one of three labels from history and demographic fields, biological and cognitive measurements, and a 64-dimensional MRI feature vector. Normal cognition and mild cognitive impairment are shared labels. The third label is AD for ADNI/AIBL and dementia for NACC. Each cohort is fitted separately. The clinical query uses the non-imaging measurements. The MRI channel receives retrieved information in the fusion stage.

## Graph representation

[DistMult](../tracekg/distmult.py) scores a directed record using 128-dimensional embeddings. For a corrupted tail $t'$ the ranking margin is one.

```math
\begin{aligned}
s(h,r,t)&=\sum_{j=1}^{128} e_{hj}r_j e_{tj} \\
\ell&=\max(0,1-s(h,r,t)+s(h,r,t')).
\end{aligned}
```

The score is symmetric in head and tail for a given relation. Direction enters explicitly through the incoming-edge index. [Graph preparation](../tracekg/graph.py) matches the DemRKG-derived anchor names in [cohort configurations](../configs) against the indexed snapshot. The global snapshot supplies the selection coordinates. A second entity table is fitted after the edge set is fixed. Relation labels group edges. ACE does not look up a trainable DistMult relation embedding per visit.

## Task-oriented refinement

Let $E_i$ contain all directed rows ending at anchor $i$. With nominal fraction $\rho$, the quota is $\lceil \rho |E_i|\rceil$. Write $z_e$ for an edge's source vector and $p_r(S)$ for the fraction of rows with relation $r$ in a nonempty set $S$. [The selector](../tracekg/models/refine.py) greedily adds the row minimizing the following cost on the enlarged subset.

```math
\mathcal{L}_i(S)=
\frac{1}{2}\left[1-\cos\left(\sum_{e\in S}z_e,\sum_{e\in E_i}z_e\right)\right]
+\frac{1}{2}\sum_r\left|p_r(S)-p_r(E_i)\right|.
```

The first term penalizes a change in neighborhood direction. Scaling sums to means would give the same cosine. The second term is total variation between the relation distributions. Neither component uses patient labels.

After greedy selection, edges whose source is also a candidate anchor receive priority. The code takes selected internal edges, remaining internal edges in index order, then remaining selected edges, deduplicating row indices and truncating at the quota. This protection can change the greedy subset.

### Local DistMult

[Local training](../tracekg/subgraph.py) starts with independent Xavier-uniform entity and relation parameters. Keep only endpoints of the retained triples. For 100 full-batch steps use Adam (0.005), eight corrupted tails per edge and the margin loss above. Reject the head and known positive tails for that head–relation pair in the retained graph. Rescale fitted entity vectors to length $\sqrt{128}$ and freeze them. Relation vectors participate in training, while inference uses type IDs to group neighbors. Global information still affects edge membership.

For each retained anchor–relation group $g$ belonging to $i$, store its mean source vector $\mu_g$, frequency $\pi_g$ within the anchor, membership indicator, and value $v_g=z_i+0.25\mu_g$. The forward cache holds two 128-vectors, one scalar and $A$ membership entries per group, all float32. For $M$ groups this costs $4M(257+A)$ bytes, excluding the anchor table and temporary activations.

## Adaptive contextual encoding

[Feature construction](../tracekg/features.py) uses only training data for fitted statistics. The observed indicator $o_j$ is one for a present field. The vector $d_j$ contains adjacent class differences of $\log((n_c+20\pi_c)/\pi_c)$, using counts in the measurement bin and the class frequencies among observed training rows. Unavailable evidence defaults to zero. $B_j$ is a centered piecewise-linear basis with up to five knots. Missing values have zero numeric, evidence and basis components.

[The reader](../tracekg/models/ace.py) combines field identity $f_j$, numeric value $x_j$, missingness, class evidence and the basis. The embeddings below have width 32.

```math
\begin{aligned}
b_j&=x_j V_j+(1-2o_j)M_j+d_jD+B_j\Delta_j \\
u_j&=\mathrm{LN}\left(f_j+b_j+\frac{\sum_{\ell\ne j}b_\ell}{\sqrt{F-1}}\right).
\end{aligned}
```

For $F$ fields let $N=\max(1,\sum_j o_j)$. A two-layer MLP with GELU and a separate linear head produce the query and null logit.

```math
\begin{aligned}
q&=\frac{\sum_j o_j\mathrm{MLP}(u_j)}{N} \\
a_0&=\frac{\sum_j o_j\mathrm{Linear}(u_j)}{N}.
\end{aligned}
```

### Entity attention and null read

The shared key projection $W$ maps 128 dimensions to 32. Anchor vectors $\hat z_i$ are normalized to length $\sqrt{128}$. The extra softmax position absorbs probability mass.

```math
\begin{aligned}
(\alpha_1,\ldots,\alpha_A,\alpha_0)&=
\mathrm{softmax}\left(\left[\frac{q^\top W\hat z_i}{\sqrt{32}}\right]_{i=1}^{A}, a_0+\log A\right) \\
m&=\sum_{i=1}^{A}\alpha_i.
\end{aligned}
```

### Relation groups and the five positions

The key for a group uses its neighbor mean. Within the groups $G_i$ of each anchor, attention is weighted by frequency. A global top five is taken after multiplying by anchor attention.

```math
\begin{aligned}
b_g^{\ast}&=\pi_g\exp\left(\sqrt{32}\cos(q,W\mu_g)\right) \\
w_g&=\alpha_i\frac{b_g^{\ast}}{\sum_{h\in G_i} b_h^{\ast}}.
\end{aligned}
```

Let $J$ contain the $K=5$ highest joint weights. The input token for each selected group is

```math
t_g=s\sqrt{128}\frac{v_g}{\|v_g\|_2}
\frac{K m w_g}{\sum_{h\in J}w_h},\quad g\in J.
```

The implementation clamps small denominators. The null option reduces magnitude while the number of positions stays five. Different positions may belong to the same anchor.

The clinical strength $s$ comes from a separate cross-fitted estimator. It picks the field with the largest frequency-weighted squared deviation of smoothed conditional class rates from the training prior. It interpolates one minus the normal-class rate, falling back to the training prior complement when the selected field is missing. With no observed fields, the final strength multiplier is zero. Class evidence and strength both use internal splits for training rows and the outer training portion for held-out rows.

## Multimodal classifier

The [backbone](../tracekg/models/backbone.py) encodes the three modalities separately. Each receiving channel queries the projected knowledge tokens through multi-head attention with a residual and layer normalization. The AIBL history channel bypasses this injection. Clinical channels then attend to one another in both directions. MRI queries their fused representation. An MLP on the concatenated clinical and updated MRI vectors returns three logits.

```math
\begin{aligned}
h'_j&=\mathrm{LN}(h_j+\mathrm{MHA}(h_j,P_jT,P_jT)) \\
\mathcal L_{\mathrm{cls}}&=-\frac{1}{B}\sum_{b=1}^B\log\mathrm{softmax}(\ell_b)_{y_b}.
\end{aligned}
```

[Training](../tracekg/train.py) uses Adam at 0.0003 and 24 epochs by default. Classification gradients update the reader and fusion layers. The offline subset is fixed. The graph margin loss, subset cost and classification loss operate at separate stages.
