import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree

# Mengambil semua konstanta dan fungsi dari file pengolahan_data
from utils.pengolahan_data import *

# =============================================================================
# 1. K-MEANS & DECISION TREE
# =============================================================================
@st.cache_data(show_spinner="Menghitung Elbow & Silhouette...")
def evaluate_k(X_scaled, k_max):
    rows = []
    for k in range(2, k_max + 1):
        km = KMeans(n_clusters=k, n_init=10, random_state=RANDOM_STATE).fit(X_scaled)
        sil = silhouette_score(X_scaled, km.labels_) if len(set(km.labels_)) > 1 else np.nan
        rows.append({"k": k, "Inertia": km.inertia_, "Silhouette": sil})
    return pd.DataFrame(rows)


def extract_rules(tree):
    """Daftar aturan pemisah dari setiap node Decision Tree (urut dari akar)."""
    t = tree.tree_
    rows, queue = [], [(0, 0)]
    while queue:
        node, depth = queue.pop(0)
        if t.children_left[node] == t.children_right[node]:   # daun
            continue
        code = FEATURES[t.feature[node]]
        rows.append({
            "Level": depth + 1,
            "Komponen Pembeda": LABELS[code],
            "Aturan (kiri = Ya)": f"{LABELS[code]} ≤ {fmt_value(code, t.threshold[node])}",
            "Jumlah Data di Node": int(t.n_node_samples[node]),
        })
        queue.append((t.children_left[node], depth + 1))
        queue.append((t.children_right[node], depth + 1))
    return pd.DataFrame(rows)


def run_analysis(prep, X_scaled, k, depth):
    X = prep.X

    # K-Means -> label cluster (diurutkan dari rata-rata upah harian terendah ke tertinggi)
    km = KMeans(n_clusters=k, n_init=10, random_state=RANDOM_STATE).fit(X_scaled)
    order = X.groupby(km.labels_)["UPAH_HARI"].mean().sort_values().index
    remap = {old: i + 1 for i, old in enumerate(order)}
    labels = pd.Series([f"Kelompok {remap[l]}" for l in km.labels_], index=X.index, name="CLUSTER")
    cluster_order = [f"Kelompok {i}" for i in range(1, k + 1)]
    sil = silhouette_score(X_scaled, km.labels_) if len(set(km.labels_)) > 1 else np.nan

    # Decision Tree: label K-Means menjadi target (fitur asli agar ambang batas mudah dibaca)
    tree = DecisionTreeClassifier(max_depth=depth, random_state=RANDOM_STATE).fit(X, labels)
    importance = pd.DataFrame({
        "Komponen": [LABELS[f] for f in FEATURES],
        "Kode": FEATURES,
        "Kepentingan": tree.feature_importances_,
    }).sort_values("Kepentingan", ascending=False).reset_index(drop=True)

    # Proyeksi PCA 2D untuk visualisasi cluster
    pca = PCA(n_components=2, random_state=RANDOM_STATE).fit(X_scaled)
    coords = pd.DataFrame(pca.transform(X_scaled), columns=["PC1", "PC2"], index=X.index)

    profile = X.assign(CLUSTER=labels).groupby("CLUSTER")[FEATURES].mean().reindex(cluster_order)
    counts = labels.value_counts().reindex(cluster_order)

    return {
        "k": k, "depth": depth, "labels": labels, "cluster_order": cluster_order,
        "silhouette": sil, "tree": tree, "accuracy": tree.score(X, labels),
        "importance": importance, "rules": extract_rules(tree), "coords": coords,
        "explained": pca.explained_variance_ratio_, "profile": profile, "counts": counts,
        "z": (profile - X.mean()) / X.std(ddof=0).replace(0, np.nan),
    }


def draw_tree(res):
    tree, depth = res["tree"], res["depth"]
    fig, ax = plt.subplots(figsize=(min(32, 5 + 3.0 * 2 ** (depth - 1)), 2.6 + 1.9 * depth))
    artists = plot_tree(
        tree, feature_names=[LABELS[f] for f in FEATURES], class_names=list(tree.classes_),
        filled=False, rounded=True, impurity=False, fontsize=9, ax=ax,
    )
    for node_id, art in enumerate(artists):       # beri warna biru sesuai kelas dominan
        try:
            cls_name = tree.classes_[int(np.argmax(tree.tree_.value[node_id]))]
            idx = res["cluster_order"].index(cls_name)
            patch = art.get_bbox_patch()
            patch.set_facecolor(CLUSTER_LIGHT[idx % len(CLUSTER_LIGHT)])
            patch.set_edgecolor(NAVY)
        except Exception:
            pass
    fig.patch.set_facecolor("#111C2F")
    ax.set_facecolor("#111C2F")
    ax.axis("off")
    return fig
