import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from collections import deque
import time

# ─────────────────────────────────────────────
#  PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Game Map Navigator – BFS",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
#  CUSTOM CSS  (dark fantasy theme)
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;700;900&family=Crimson+Text:ital,wght@0,400;0,600;1,400&display=swap');

:root {
    --gold:   #d4a843;
    --dark:   #0d0d14;
    --mid:    #1a1a2e;
    --card:   #16213e;
    --border: #2d2d5e;
    --red:    #c0392b;
    --green:  #27ae60;
    --text:   #e8e0d0;
}

html, body, [class*="css"] {
    font-family: 'Crimson Text', Georgia, serif;
    background-color: var(--dark);
    color: var(--text);
}

h1, h2, h3, h4 {
    font-family: 'Cinzel', serif !important;
    color: var(--gold) !important;
    letter-spacing: 0.04em;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d0d18 0%, #12122a 100%);
    border-right: 1px solid var(--border);
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    font-size: 1.1rem !important;
}

/* Selectboxes / inputs */
div[data-baseweb="select"] > div {
    background-color: var(--card) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
    font-family: 'Crimson Text', serif !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #7b3f00, #c0781a) !important;
    color: #fff8ee !important;
    font-family: 'Cinzel', serif !important;
    font-weight: 700 !important;
    letter-spacing: 0.08em !important;
    border: 1px solid var(--gold) !important;
    border-radius: 4px !important;
    padding: 0.55rem 1.4rem !important;
    transition: all .25s ease !important;
    text-transform: uppercase;
    font-size: 0.85rem !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #c0781a, #d4a843) !important;
    box-shadow: 0 0 18px rgba(212,168,67,.4) !important;
}

/* Metric cards */
div[data-testid="metric-container"] {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1rem !important;
}
div[data-testid="metric-container"] label {
    color: var(--gold) !important;
    font-family: 'Cinzel', serif !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.06em;
}
div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
    font-family: 'Cinzel', serif !important;
    color: var(--text) !important;
    font-size: 1.5rem !important;
}

/* Expander */
details summary {
    font-family: 'Cinzel', serif !important;
    color: var(--gold) !important;
    font-weight: 700;
}

/* Info / success / warning boxes */
div[data-testid="stAlert"] {
    border-radius: 6px !important;
}

/* Code blocks */
code, pre {
    font-size: 0.82rem !important;
    background: #0a0a18 !important;
    color: #a0d8a0 !important;
}

/* Tab styling */
button[data-baseweb="tab"] {
    font-family: 'Cinzel', serif !important;
    font-size: 0.82rem !important;
    color: var(--text) !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--gold) !important;
    border-bottom-color: var(--gold) !important;
}

/* path card */
.path-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-left: 4px solid var(--gold);
    border-radius: 6px;
    padding: 1.1rem 1.4rem;
    margin-bottom: 0.8rem;
}
.path-step {
    display: inline-block;
    background: rgba(212,168,67,.15);
    border: 1px solid rgba(212,168,67,.35);
    border-radius: 4px;
    padding: 0.25rem 0.6rem;
    margin: 0.15rem;
    font-family: 'Cinzel', serif;
    font-size: 0.8rem;
    color: var(--gold);
}
.arrow {
    color: #555;
    margin: 0 0.2rem;
    font-size: 1rem;
}
.no-path {
    background: rgba(192,57,43,.15);
    border: 1px solid rgba(192,57,43,.4);
    border-radius: 6px;
    padding: 1rem;
    color: #e57373;
    font-family: 'Cinzel', serif;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
#  GAME WORLD DATA
# ─────────────────────────────────────────────
NODE_TYPES = {
    "Kota Utama":     {"icon": "🏰", "color": "#d4a843", "type": "city"},
    "Desa Selatan":   {"icon": "🏘️", "color": "#8fbc8f", "type": "village"},
    "Hutan Lebat":    {"icon": "🌲", "color": "#2d7a2d", "type": "forest"},
    "Gua Gelap":      {"icon": "🕳️", "color": "#5c4a3a", "type": "cave"},
    "Kastil Timur":   {"icon": "🗼", "color": "#b8860b", "type": "castle"},
    "Danau Biru":     {"icon": "🌊", "color": "#1a6b9a", "type": "lake"},
    "Padang Savana":  {"icon": "🌾", "color": "#c8a84b", "type": "plain"},
    "Pegunungan":     {"icon": "⛰️", "color": "#7a7a7a", "type": "mountain"},
    "Kuil Kuno":      {"icon": "🏛️", "color": "#9b59b6", "type": "temple"},
    "Pelabuhan":      {"icon": "⚓", "color": "#2980b9", "type": "port"},
    "Pasar Sihir":    {"icon": "✨", "color": "#e91e97", "type": "market"},
    "Dungeon Merah":  {"icon": "💀", "color": "#c0392b", "type": "dungeon"},
}

EDGES = [
    ("Kota Utama",   "Desa Selatan"),
    ("Kota Utama",   "Hutan Lebat"),
    ("Kota Utama",   "Pelabuhan"),
    ("Kota Utama",   "Pasar Sihir"),
    ("Desa Selatan", "Padang Savana"),
    ("Desa Selatan", "Hutan Lebat"),
    ("Hutan Lebat",  "Gua Gelap"),
    ("Hutan Lebat",  "Pegunungan"),
    ("Gua Gelap",    "Dungeon Merah"),
    ("Gua Gelap",    "Kastil Timur"),
    ("Kastil Timur", "Kuil Kuno"),
    ("Kastil Timur", "Pegunungan"),
    ("Danau Biru",   "Padang Savana"),
    ("Danau Biru",   "Pelabuhan"),
    ("Danau Biru",   "Kuil Kuno"),
    ("Padang Savana","Pasar Sihir"),
    ("Pegunungan",   "Kuil Kuno"),
    ("Pelabuhan",    "Pasar Sihir"),
    ("Pasar Sihir",  "Dungeon Merah"),
]

# Fixed positions for consistent layout (fantasy map feel)
POS = {
    "Kota Utama":    (0.50, 0.75),
    "Desa Selatan":  (0.30, 0.55),
    "Hutan Lebat":   (0.20, 0.70),
    "Gua Gelap":     (0.10, 0.55),
    "Kastil Timur":  (0.15, 0.35),
    "Danau Biru":    (0.55, 0.42),
    "Padang Savana": (0.40, 0.38),
    "Pegunungan":    (0.30, 0.20),
    "Kuil Kuno":     (0.50, 0.18),
    "Pelabuhan":     (0.75, 0.60),
    "Pasar Sihir":   (0.70, 0.42),
    "Dungeon Merah": (0.75, 0.20),
}


# ─────────────────────────────────────────────
#  GRAPH BUILDER
# ─────────────────────────────────────────────
def build_graph() -> nx.Graph:
    G = nx.Graph()
    for node in NODE_TYPES:
        G.add_node(node, **NODE_TYPES[node])
    G.add_edges_from(EDGES)
    return G


# ─────────────────────────────────────────────
#  BFS IMPLEMENTATION (pure Python, no nx)
# ─────────────────────────────────────────────
def bfs(graph: nx.Graph, start: str, goal: str):
    """
    BFS menggunakan adjacency list dari NetworkX.
    Mengembalikan (path, visited_order, bfs_steps_detail).
    """
    if start == goal:
        return [start], [start], []

    visited = set([start])
    queue   = deque([[start]])          # antrian berisi path
    bfs_steps = []                      # untuk visualisasi log

    while queue:
        path = queue.popleft()
        current = path[-1]
        neighbors = sorted(graph.neighbors(current))  # deterministic order

        step_info = {
            "current":   current,
            "neighbors": neighbors,
            "path_so_far": path.copy(),
        }
        bfs_steps.append(step_info)

        for neighbor in neighbors:
            if neighbor not in visited:
                visited.add(neighbor)
                new_path = path + [neighbor]
                if neighbor == goal:
                    return new_path, list(visited), bfs_steps
                queue.append(new_path)

    return None, list(visited), bfs_steps  # tidak ada jalur


# ─────────────────────────────────────────────
#  ADJACENCY LIST (for display)
# ─────────────────────────────────────────────
def get_adjacency_list(G: nx.Graph) -> dict:
    return {node: sorted(G.neighbors(node)) for node in G.nodes()}


# ─────────────────────────────────────────────
#  GRAPH VISUALIZER
# ─────────────────────────────────────────────
def draw_graph(G: nx.Graph, path: list = None, start: str = None, goal: str = None):
    fig, ax = plt.subplots(figsize=(14, 9))
    fig.patch.set_facecolor("#0d0d14")
    ax.set_facecolor("#0d0d14")

    # Edge colors
    edge_colors = []
    edge_widths = []
    if path and len(path) > 1:
        path_edges = set(zip(path[:-1], path[1:])) | set(zip(path[1:], path[:-1]))
        for u, v in G.edges():
            if (u, v) in path_edges or (v, u) in path_edges:
                edge_colors.append("#d4a843")
                edge_widths.append(4.5)
            else:
                edge_colors.append("#2d2d5e")
                edge_widths.append(1.2)
    else:
        edge_colors = ["#2d2d5e"] * G.number_of_edges()
        edge_widths = [1.2]  * G.number_of_edges()

    nx.draw_networkx_edges(
        G, POS, ax=ax,
        edge_color=edge_colors,
        width=edge_widths,
        alpha=0.85,
        style="solid",
    )

    # Node colors
    node_color_list = []
    node_size_list  = []
    for node in G.nodes():
        if node == start:
            node_color_list.append("#27ae60")
            node_size_list.append(1400)
        elif node == goal:
            node_color_list.append("#c0392b")
            node_size_list.append(1400)
        elif path and node in path:
            node_color_list.append("#d4a843")
            node_size_list.append(1100)
        else:
            node_color_list.append(NODE_TYPES[node]["color"])
            node_size_list.append(800)

    nx.draw_networkx_nodes(
        G, POS, ax=ax,
        node_color=node_color_list,
        node_size=node_size_list,
        alpha=0.95,
        linewidths=2,
        edgecolors="#d4a843" if path else "#555",
    )

    # Labels with icons
    labels = {n: f"{NODE_TYPES[n]['icon']}\n{n}" for n in G.nodes()}
    nx.draw_networkx_labels(
        G, POS, labels, ax=ax,
        font_size=7.5,
        font_color="#e8e0d0",
        font_family="DejaVu Sans",
    )

    # Legend
    legend_items = [
        mpatches.Patch(color="#27ae60", label="Start"),
        mpatches.Patch(color="#c0392b", label="Tujuan"),
        mpatches.Patch(color="#d4a843", label="Jalur BFS"),
        mpatches.Patch(color="#2d2d5e", label="Jalur Lain"),
    ]
    ax.legend(
        handles=legend_items,
        loc="lower right",
        facecolor="#16213e",
        edgecolor="#2d2d5e",
        labelcolor="#e8e0d0",
        fontsize=9,
    )

    ax.set_title(
        "⚔️  PETA DUNIA FANTASI  ⚔️",
        fontsize=16,
        color="#d4a843",
        pad=14,
        fontfamily="DejaVu Sans",
        fontweight="bold",
    )
    ax.axis("off")
    plt.tight_layout()
    return fig


# ─────────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────────
G = build_graph()
nodes = sorted(G.nodes())

# ── Header ──────────────────────────────────
st.markdown("""
<div style='text-align:center; padding: 1.5rem 0 0.5rem;'>
  <h1 style='font-size:2.3rem; margin:0; letter-spacing:.1em;'>⚔️ Game Map Navigator ⚔️</h1>
  <p style='color:#8070a0; font-family:"Crimson Text",serif; font-size:1.1rem; margin-top:.3rem;'>
      Breadth-First Search · Dunia Fantasi · Graph Navigator
  </p>
</div>
<hr style='border-color:#2d2d5e; margin-bottom:1.5rem;'>
""", unsafe_allow_html=True)

# ── Sidebar ──────────────────────────────────
with st.sidebar:
    st.markdown("## 🗺️ Navigasi")
    st.markdown("---")

    start_node = st.selectbox(
        "📍 Lokasi Awal",
        nodes,
        index=nodes.index("Kota Utama"),
        help="Pilih area awal perjalananmu",
    )
    goal_node = st.selectbox(
        "🎯 Lokasi Tujuan",
        nodes,
        index=nodes.index("Dungeon Merah"),
        help="Pilih area tujuan perjalananmu",
    )

    st.markdown("---")
    find_btn = st.button("🔍 Cari Jalur BFS", use_container_width=True)

    st.markdown("---")
    st.markdown("### 📊 Info Peta")
    st.metric("Total Area (Node)", G.number_of_nodes())
    st.metric("Total Jalur (Edge)", G.number_of_edges())
    st.metric("Algoritma", "BFS")

    st.markdown("---")
    st.markdown("""
    <small style='color:#5a5a8a; font-family:"Crimson Text",serif; line-height:1.6;'>
    🟢 Titik Awal &nbsp;|&nbsp; 🔴 Tujuan<br>
    🟡 Jalur Terpendek BFS<br>
    ⚪ Node Lainnya
    </small>
    """, unsafe_allow_html=True)

# ── Tabs ─────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["🗺️ Peta & Navigasi", "📚 Tentang BFS", "🔗 Adjacency List", "📋 Log BFS"])

# ── TAB 1: MAP & NAVIGATION ──────────────────
with tab1:

    # Run BFS
    path, visited_order, bfs_steps = None, [], []
    if find_btn or "path" not in st.session_state:
        if start_node == goal_node:
            st.warning("⚠️ Lokasi awal dan tujuan sama!")
        else:
            path, visited_order, bfs_steps = bfs(G, start_node, goal_node)
            st.session_state["path"]         = path
            st.session_state["visited"]      = visited_order
            st.session_state["bfs_steps"]    = bfs_steps
            st.session_state["start"]        = start_node
            st.session_state["goal"]         = goal_node
    else:
        path         = st.session_state.get("path")
        visited_order = st.session_state.get("visited", [])
        bfs_steps    = st.session_state.get("bfs_steps", [])
        start_node   = st.session_state.get("start", start_node)
        goal_node    = st.session_state.get("goal", goal_node)

    # Result summary
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        start_icon = NODE_TYPES[start_node]["icon"]
        st.metric(f"{start_icon} Awal", start_node.split()[0])
    with col2:
        goal_icon = NODE_TYPES[goal_node]["icon"]
        st.metric(f"{goal_icon} Tujuan", goal_node.split()[0])
    with col3:
        if path:
            st.metric("⚡ Langkah", len(path) - 1)
        else:
            st.metric("⚡ Langkah", "—")
    with col4:
        st.metric("🔍 Node Dikunjungi", len(visited_order) if visited_order else "—")

    st.markdown("<br>", unsafe_allow_html=True)

    # Graph visualization
    fig = draw_graph(G, path, start_node, goal_node)
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

    # Path result
    st.markdown("### 🏆 Hasil Pencarian BFS")
    if path:
        steps_html = ""
        for i, node in enumerate(path):
            icon = NODE_TYPES[node]["icon"]
            steps_html += f'<span class="path-step">{icon} {node}</span>'
            if i < len(path) - 1:
                steps_html += '<span class="arrow">→</span>'

        st.markdown(f"""
        <div class="path-card">
            <strong style='color:#d4a843; font-family:Cinzel,serif; font-size:.85rem;
                            letter-spacing:.06em; text-transform:uppercase;'>
                Jalur Terpendek ({len(path)-1} langkah)
            </strong><br><br>
            {steps_html}
        </div>
        """, unsafe_allow_html=True)

        st.success(f"✅ Jalur ditemukan! Dari **{start_node}** ke **{goal_node}** dalam **{len(path)-1} langkah**.")
    else:
        st.markdown("""
        <div class="no-path">💀 Tidak ada jalur yang ditemukan antara kedua lokasi.</div>
        """, unsafe_allow_html=True)


# ── TAB 2: ABOUT BFS ─────────────────────────
with tab2:
    st.markdown("## 📚 Algoritma Breadth-First Search (BFS)")

    col_a, col_b = st.columns([1.2, 1])
    with col_a:
        st.markdown("""
        ### Apa itu BFS?
        **Breadth-First Search (BFS)** adalah algoritma penelusuran graph yang menjelajahi
        semua node pada jarak (level) tertentu dari titik awal sebelum bergerak ke level berikutnya.
        BFS menggunakan struktur data **Queue (antrian)** untuk melacak node yang perlu dikunjungi.

        ### Mengapa BFS untuk Jalur Terpendek?
        BFS **menjamin jalur terpendek** (berdasarkan jumlah langkah / edge) pada graph
        tak berbobot *(unweighted graph)* karena:
        - Selalu mengeksplorasi node terdekat lebih dulu.
        - Node pertama yang mencapai tujuan pasti melalui jalur terpendek.
        """)

    with col_b:
        st.markdown("### ⚙️ Kompleksitas")
        metrics_data = {
            "Time Complexity":  "O(V + E)",
            "Space Complexity": "O(V)",
            "Struktur Data":    "Queue (FIFO)",
            "Graph Type":       "Unweighted",
            "Jaminan Optimal":  "✅ Ya",
        }
        for k, v in metrics_data.items():
            st.markdown(
                f"<div style='background:#16213e; border:1px solid #2d2d5e; border-radius:5px;"
                f"padding:.5rem .8rem; margin:.3rem 0; display:flex; justify-content:space-between;'>"
                f"<span style='color:#8a8ab0;font-family:Cinzel,serif;font-size:.78rem;'>{k}</span>"
                f"<span style='color:#d4a843;font-family:Cinzel,serif;font-weight:700;font-size:.85rem;'>{v}</span>"
                f"</div>",
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.markdown("### 🔄 Langkah-Langkah Algoritma BFS")

    steps_bfs = [
        ("1", "Inisialisasi",    "Masukkan node awal ke dalam Queue. Tandai sebagai dikunjungi."),
        ("2", "Dequeue",         "Ambil node dari depan Queue (node saat ini)."),
        ("3", "Periksa Tujuan",  "Apakah node saat ini = tujuan? Jika ya → kembalikan jalur."),
        ("4", "Eksplorasi",      "Tambahkan semua tetangga yang belum dikunjungi ke Queue."),
        ("5", "Ulangi",          "Kembali ke langkah 2 hingga Queue kosong atau tujuan ditemukan."),
        ("6", "Tidak Ada Jalur", "Jika Queue kosong dan tujuan belum ditemukan → tidak ada jalur."),
    ]
    for num, title, desc in steps_bfs:
        st.markdown(
            f"<div style='display:flex; gap:1rem; align-items:flex-start; "
            f"background:#16213e; border:1px solid #2d2d5e; border-radius:6px; "
            f"padding:.75rem 1rem; margin:.4rem 0;'>"
            f"<span style='background:#d4a843; color:#0d0d14; font-family:Cinzel,serif; "
            f"font-weight:900; border-radius:50%; width:28px; height:28px; "
            f"display:flex; align-items:center; justify-content:center; "
            f"flex-shrink:0; font-size:.8rem;'>{num}</span>"
            f"<div><strong style='color:#d4a843; font-family:Cinzel,serif; "
            f"font-size:.85rem;'>{title}</strong><br>"
            f"<span style='font-size:.95rem;'>{desc}</span></div></div>",
            unsafe_allow_html=True,
        )

    st.markdown("---")
    with st.expander("💻 Lihat Implementasi BFS (Python)"):
        st.code("""
from collections import deque

def bfs(graph: dict, start: str, goal: str):
    \"\"\"
    BFS pada adjacency list.
    Mengembalikan jalur terpendek (list node) atau None.
    \"\"\"
    if start == goal:
        return [start]

    visited = set([start])
    queue   = deque([[start]])   # setiap elemen adalah PATH, bukan node

    while queue:
        path    = queue.popleft()
        current = path[-1]

        for neighbor in graph[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                new_path = path + [neighbor]

                if neighbor == goal:
                    return new_path          # ← jalur terpendek ditemukan!

                queue.append(new_path)

    return None  # tidak ada jalur


# Contoh penggunaan
graph = {
    "Kota Utama":  ["Hutan Lebat", "Pelabuhan"],
    "Hutan Lebat": ["Kota Utama", "Gua Gelap"],
    "Gua Gelap":   ["Hutan Lebat", "Dungeon Merah"],
    "Pelabuhan":   ["Kota Utama"],
    "Dungeon Merah": ["Gua Gelap"],
}

jalur = bfs(graph, "Kota Utama", "Dungeon Merah")
print(jalur)
# Output: ['Kota Utama', 'Hutan Lebat', 'Gua Gelap', 'Dungeon Merah']
        """, language="python")


# ── TAB 3: ADJACENCY LIST ────────────────────
with tab3:
    st.markdown("## 🔗 Representasi Adjacency List")
    st.markdown("""
    Adjacency list adalah cara merepresentasikan graph di mana setiap node
    menyimpan daftar tetangganya. Ini efisien untuk graph yang *sparse* (sedikit edge).
    """)

    adj = get_adjacency_list(G)
    col_left, col_right = st.columns(2)

    nodes_list = list(adj.keys())
    half = len(nodes_list) // 2

    for i, col in enumerate([col_left, col_right]):
        with col:
            chunk = nodes_list[:half] if i == 0 else nodes_list[half:]
            for node in chunk:
                nbrs = adj[node]
                icon = NODE_TYPES[node]["icon"]
                nbr_str = ", ".join(
                    f"{NODE_TYPES[n]['icon']} {n}" for n in nbrs
                ) if nbrs else "—"
                st.markdown(
                    f"<div style='background:#16213e; border:1px solid #2d2d5e; "
                    f"border-left:3px solid {NODE_TYPES[node]['color']}; "
                    f"border-radius:5px; padding:.6rem .9rem; margin:.3rem 0;'>"
                    f"<strong style='color:#d4a843; font-family:Cinzel,serif; "
                    f"font-size:.82rem;'>{icon} {node}</strong><br>"
                    f"<span style='font-size:.88rem; color:#a090b0;'>→ {nbr_str}</span>"
                    f"</div>",
                    unsafe_allow_html=True,
                )

    st.markdown("---")
    with st.expander("🐍 Lihat sebagai Python dict"):
        adj_simple = {k: list(v) for k, v in adj.items()}
        st.code(str(adj_simple).replace("], '", "],\n '"), language="python")


# ── TAB 4: BFS LOG ───────────────────────────
with tab4:
    st.markdown("## 📋 Log Langkah-Langkah BFS")

    bfs_steps_disp = st.session_state.get("bfs_steps", [])
    start_disp     = st.session_state.get("start", "—")
    goal_disp      = st.session_state.get("goal", "—")

    if not bfs_steps_disp:
        st.info("Klik **Cari Jalur BFS** di sidebar untuk melihat log BFS.")
    else:
        st.markdown(
            f"Pencarian BFS dari **{start_disp}** → **{goal_disp}** "
            f"| Total iterasi: **{len(bfs_steps_disp)}**"
        )
        st.markdown("---")
        for i, step in enumerate(bfs_steps_disp):
            cur  = step["current"]
            nbrs = step["neighbors"]
            pth  = step["path_so_far"]

            icon = NODE_TYPES[cur]["icon"]
            clr  = NODE_TYPES[cur]["color"]

            nbr_html = "".join(
                f"<span style='background:rgba(212,168,67,.12); border:1px solid rgba(212,168,67,.3);"
                f"border-radius:3px; padding:.15rem .4rem; margin:.1rem; font-size:.78rem;"
                f"color:#c8b870;'>{NODE_TYPES[n]['icon']} {n}</span>"
                for n in nbrs
            ) or "<em style='color:#555;'>tidak ada</em>"

            path_html = " → ".join(
                f"<span style='color:#d4a843;'>{NODE_TYPES[p]['icon']} {p}</span>"
                for p in pth
            )

            st.markdown(
                f"<div style='background:#16213e; border:1px solid #2d2d5e; "
                f"border-left:3px solid {clr}; border-radius:6px; "
                f"padding:.7rem 1rem; margin:.4rem 0;'>"
                f"<div style='display:flex; gap:.6rem; align-items:center; margin-bottom:.4rem;'>"
                f"<span style='background:#2d2d5e; color:#d4a843; font-family:Cinzel,serif; "
                f"font-size:.72rem; border-radius:3px; padding:.1rem .4rem;'>STEP {i+1}</span>"
                f"<strong style='font-family:Cinzel,serif; font-size:.85rem; color:#e8e0d0;'>"
                f"{icon} {cur}</strong></div>"
                f"<div style='font-size:.83rem; margin:.2rem 0;'>"
                f"<span style='color:#8a8ab0;'>Tetangga: </span>{nbr_html}</div>"
                f"<div style='font-size:.8rem; color:#6a6a9a; margin-top:.3rem;'>"
                f"Path sejauh ini: {path_html}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )


# ── Footer ───────────────────────────────────
st.markdown("""
<hr style='border-color:#2d2d5e; margin-top:2rem;'>
<div style='text-align:center; color:#3a3a6a; font-family:"Crimson Text",serif; font-size:.88rem; padding-bottom:1rem;'>
    Game Map Navigator – BFS &nbsp;|&nbsp; Python · NetworkX · Streamlit &nbsp;|&nbsp; Struktur Data & Algoritma
</div>
""", unsafe_allow_html=True)
