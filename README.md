# 🗺️ Game Map Navigator — BFS

**Mata Kuliah:** Struktur Data & Algoritma  
**Topik:** Graph & Breadth-First Search (BFS)  
**Platform:** Streamlit · Python

---

## 📋 Deskripsi Proyek

Game Map Navigator adalah aplikasi web interaktif yang mensimulasikan sistem navigasi peta dalam game RPG berbasis dunia fantasi. Sistem menggunakan struktur data **Graph (Adjacency List)** dan algoritma **Breadth-First Search (BFS)** untuk menemukan jalur terpendek (berdasarkan jumlah langkah) antara dua area dalam peta.

---

## 🏗️ Struktur Folder

```
game_map_navigator/
├── app.py              # Aplikasi utama Streamlit
├── requirements.txt    # Dependensi Python
├── README.md           # Dokumentasi proyek
└── .streamlit/
    └── config.toml     # Konfigurasi tema Streamlit (opsional)
```

---

## 🧩 Konsep Utama

### 1. Graph dengan Adjacency List

```
Graph G = (V, E)
  V = himpunan node (area game)
  E = himpunan edge (jalur antar area)
```

Representasi adjacency list:
```python
adjacency_list = {
    "Kota Utama":   ["Desa Selatan", "Hutan Lebat", "Pelabuhan", "Pasar Sihir"],
    "Hutan Lebat":  ["Kota Utama", "Desa Selatan", "Gua Gelap", "Pegunungan"],
    "Gua Gelap":    ["Hutan Lebat", "Dungeon Merah", "Kastil Timur"],
    ...
}
```

### 2. Algoritma BFS

```
Input : Graph G, node awal s, node tujuan t
Output: Jalur terpendek s → t (list of nodes), atau None

1. Inisialisasi: visited = {s}, queue = [[s]]
2. While queue tidak kosong:
   a. path = dequeue(queue)
   b. current = path[-1]
   c. If current == t → return path
   d. For setiap neighbor ∈ G.neighbors(current):
      If neighbor ∉ visited:
         visited.add(neighbor)
         queue.append(path + [neighbor])
3. Return None  // tidak ada jalur
```

**Kompleksitas:**
- Time  : O(V + E)
- Space : O(V)

---

## 🗺️ Data Peta Game

| Node | Tipe | Deskripsi |
|------|------|-----------|
| 🏰 Kota Utama | City | Hub utama dunia game |
| 🏘️ Desa Selatan | Village | Desa kecil di selatan |
| 🌲 Hutan Lebat | Forest | Hutan berbahaya |
| 🕳️ Gua Gelap | Cave | Gua penuh misteri |
| 🗼 Kastil Timur | Castle | Kastil tua di timur |
| 🌊 Danau Biru | Lake | Danau tenang |
| 🌾 Padang Savana | Plain | Ladang terbuka |
| ⛰️ Pegunungan | Mountain | Pegunungan tinggi |
| 🏛️ Kuil Kuno | Temple | Kuil bersejarah |
| ⚓ Pelabuhan | Port | Pelabuhan ramai |
| ✨ Pasar Sihir | Market | Pasar sihir |
| 💀 Dungeon Merah | Dungeon | Dungeon paling berbahaya |

**Total:** 12 node, 19 edge

---

## 🚀 Cara Menjalankan

### Lokal
```bash
# 1. Clone atau salin folder proyek
cd game_map_navigator

# 2. Install dependensi
pip install -r requirements.txt

# 3. Jalankan Streamlit
streamlit run app.py
```

Buka browser di `http://localhost:8501`

### Streamlit Cloud
1. Push proyek ke GitHub repository
2. Buka [share.streamlit.io](https://share.streamlit.io)
3. Klik **New app**
4. Isi: repo, branch (`main`), path (`app.py`)
5. Klik **Deploy**

---

## 📸 Fitur Aplikasi

| Tab | Konten |
|-----|--------|
| 🗺️ Peta & Navigasi | Graph visual + hasil BFS interaktif |
| 📚 Tentang BFS | Penjelasan algoritma + pseudocode + kode Python |
| 🔗 Adjacency List | Representasi graph lengkap |
| 📋 Log BFS | Step-by-step trace eksekusi BFS |

---

## 🧠 Kesimpulan

BFS adalah algoritma yang tepat untuk masalah pencarian jalur terpendek pada **graph tak berbobot** karena:
1. Mengeksplorasi level demi level (BFS = Layer-by-layer)
2. Node tujuan pertama yang ditemukan **pasti** melalui jalur terpendek
3. Kompleksitas waktu linier O(V+E) — efisien untuk graph spars

---

*Proyek dibuat menggunakan Python, Streamlit, NetworkX, dan Matplotlib.*
