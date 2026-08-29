import sys
import io
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from Bio import Phylo
from Bio.Seq import Seq
from Bio.SeqRecord import SeqRecord
from Bio.Align import MultipleSeqAlignment
from Bio.Phylo.TreeConstruction import DistanceCalculator, DistanceTreeConstructor

# Import PrimerScope internal engine
from app.engine.validator_service import validate_primers_against_sequences
from app.sample_data.samples import PRESETS, SAMPLE_COVID_SPIKE, SAMPLE_BETA_LACTAMASE

st.set_page_config(
    page_title="PrimerScope",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #0D9488;
        margin-bottom: 0.1rem;
    }
    .subtitle {
        font-size: 1.0rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .metric-box {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #0F172A;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #64748B;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-title">🧬 PrimerScope</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">ウイルスプライマー統合評価・In-silico PCR ＆ 系統樹解析プラットフォーム</div>', unsafe_allow_html=True)

# Sidebar
st.sidebar.header("⚙️ 設定 ＆ プリセット")
preset_choice = st.sidebar.selectbox(
    "デモプリセットの選択",
    ["選択しない（自由入力）", "SARS-CoV-2 Spike RBD 変異株セット", "β-ラクタマーゼ耐性遺伝子セット"]
)

# Initialize Session State
if "fwd_primer" not in st.session_state:
    st.session_state.fwd_primer = "CCAGAACTCAATTACCCCCT"
if "rev_primer" not in st.session_state:
    st.session_state.rev_primer = "ACTTTGTCAGGGTAATAAACACC"
if "probe" not in st.session_state:
    st.session_state.probe = ""
if "target_seqs" not in st.session_state:
    st.session_state.target_seqs = SAMPLE_COVID_SPIKE

if preset_choice == "SARS-CoV-2 Spike RBD 変異株セット":
    st.session_state.fwd_primer = "CCAGAACTCAATTACCCCCT"
    st.session_state.rev_primer = "ACTTTGTCAGGGTAATAAACACC"
    st.session_state.probe = ""
    st.session_state.target_seqs = SAMPLE_COVID_SPIKE
elif preset_choice == "β-ラクタマーゼ耐性遺伝子セット":
    st.session_state.fwd_primer = "ATCAGTTGGGTGCACGAGTG"
    st.session_state.rev_primer = "CGTGTTACATGATCCCCCAT"
    st.session_state.probe = ""
    st.session_state.target_seqs = SAMPLE_BETA_LACTAMASE

# Navigation Tabs
tab_validator, tab_phylo, tab_guide = st.tabs([
    "🧪 自作プライマー検証 (In-silico PCR)",
    "🌳 系統樹解析 (Phylogeny)",
    "📖 利用ガイド・仕様"
])

# ==============================================================================
# TAB 1: VALIDATOR
# ==============================================================================
with tab_validator:
    col_input1, col_input2 = st.columns([1, 1])

    with col_input1:
        st.subheader("1. プライマー / プローブ配列 (5' → 3')")
        fwd = st.text_input("Forward Primer (必須)", value=st.session_state.fwd_primer, key="inp_fwd").strip().upper()
        rev = st.text_input("Reverse Primer (必須)", value=st.session_state.rev_primer, key="inp_rev").strip().upper()
        prb = st.text_input("Probe (任意・TaqMan用)", value=st.session_state.probe, key="inp_prb").strip().upper()

        with st.expander("🛠️ 反応条件・ミスマッチ許容設定"):
            min_amp = st.number_input("最小アンプリコン長 (bp)", min_value=30, max_value=2000, value=50)
            max_amp = st.number_input("最大アンプリコン長 (bp)", min_value=50, max_value=10000, value=1500)
            max_mm = st.slider("最大許容ミスマッチ数", min_value=0, max_value=5, value=2)
            max_3p_mm = st.slider("3'末端側 (5bp) 許容ミスマッチ数", min_value=0, max_value=2, value=1)
            na_conc = st.number_input("[Na+] 濃度 (mM)", value=50.0)
            primer_conc = st.number_input("プライマー濃度 (nM)", value=200.0)

    with col_input2:
        st.subheader("2. 標的配列 (FASTA または プレーンテキスト)")
        targets = st.text_area(
            "FASTA形式配列群",
            value=st.session_state.target_seqs,
            height=280,
            help="複数配列（>ヘッダー 配列）を入力してください。"
        )

    btn_run = st.button("🚀 In-silico PCR 検証を実行する", type="primary", use_container_width=True)

    if btn_run or "analysis_result" in st.session_state:
        if btn_run:
            if not fwd or not rev:
                st.error("Forward プライマーと Reverse プライマーの両方を入力してください。")
            elif not targets.strip():
                st.error("標的配列を入力してください。")
            else:
                with st.spinner("In-silico PCR 及び結合親和性シミュレーションを実行中..."):
                    res = validate_primers_against_sequences(
                        forward_primer=fwd,
                        reverse_primer=rev,
                        target_input=targets,
                        probe=prb if prb else None,
                        min_amplicon_size=min_amp,
                        max_amplicon_size=max_amp,
                        max_mismatches=max_mm,
                        max_3prime_mismatches=max_3p_mm,
                        na_conc_mM=na_conc,
                        primer_conc_nM=primer_conc
                    )
                    st.session_state.analysis_result = res

        if "analysis_result" in st.session_state:
            res = st.session_state.analysis_result

            if not res.get("success", False):
                st.error(f"解析エラー: {res.get('error_type', 'UNKNOWN')}")
                st.json(res.get("errors", {}))
            else:
                st.markdown("---")
                st.subheader("📊 検証結果サマリー")

                # Metrics Row
                m1, m2, m3, m4, m5 = st.columns(5)
                fwd_prop = res["forward_properties"]
                rev_prop = res["reverse_properties"]
                summary = res["summary"]

                with m1:
                    st.markdown(f'<div class="metric-box"><div class="metric-value">{summary["coverage_rate"]}%</div><div class="metric-label">カバレッジ率 ({summary["amplified_count"]}/{summary["total_sequences"]})</div></div>', unsafe_allow_html=True)
                with m2:
                    st.markdown(f'<div class="metric-box"><div class="metric-value">{fwd_prop["tm"]} °C</div><div class="metric-label">Forward Tm (GC: {fwd_prop["gc_content"]}%)</div></div>', unsafe_allow_html=True)
                with m3:
                    st.markdown(f'<div class="metric-box"><div class="metric-value">{rev_prop["tm"]} °C</div><div class="metric-label">Reverse Tm (GC: {rev_prop["gc_content"]}%)</div></div>', unsafe_allow_html=True)
                with m4:
                    tm_diff = round(abs(fwd_prop["tm"] - rev_prop["tm"]), 1)
                    st.markdown(f'<div class="metric-box"><div class="metric-value">{tm_diff} °C</div><div class="metric-label">ΔTm (推奨 ≤ 3°C)</div></div>', unsafe_allow_html=True)
                with m5:
                    avg_size = summary.get("avg_amplicon_size", 0)
                    st.markdown(f'<div class="metric-box"><div class="metric-value">{avg_size} bp</div><div class="metric-label">平均アンプリコン長</div></div>', unsafe_allow_html=True)

                # Properties Details
                st.markdown("##### 🔬 プライマー物性値・リスク評価")
                prop_cols = st.columns(2)
                with prop_cols[0]:
                    st.info(f"**Forward**: {fwd_prop['length']} bp | ヘアピン: {fwd_prop['hairpin_risk']} | 自己ダイマー: {fwd_prop['self_dimer_risk']}")
                with prop_cols[1]:
                    st.info(f"**Reverse**: {rev_prop['length']} bp | ヘアピン: {rev_prop['hairpin_risk']} | 自己ダイマー: {rev_prop['self_dimer_risk']}")

                # Detailed Table
                st.markdown("##### 📋 配列別 In-silico PCR 増幅判定")
                table_rows = []
                for seq_res in res.get("sequence_results", []):
                    amp = seq_res.get("amplicon")
                    table_rows.append({
                        "配列名": seq_res["header"],
                        "増幅判定": "🟢 増幅成功" if seq_res["status"] == "AMPLIFIED" else "🔴 増幅なし",
                        "アンプリコン長 (bp)": amp["size"] if amp else "-",
                        "Fwd 結合位置": f"{amp['forward_binding']['start']}-{amp['forward_binding']['end']}" if amp else "-",
                        "Fwd ミスマッチ": amp["forward_binding"]["mismatches"] if amp else "-",
                        "Rev 結合位置": f"{amp['reverse_binding']['start']}-{amp['reverse_binding']['end']}" if amp else "-",
                        "Rev ミスマッチ": amp["reverse_binding"]["mismatches"] if amp else "-",
                    })

                df_results = pd.DataFrame(table_rows)
                st.dataframe(df_results, use_container_width=True)

                # CSV Download
                csv_data = df_results.to_csv(index=False).encode('utf-8_sig')
                st.download_button(
                    label="📥 検証結果テーブルを CSV でダウンロード",
                    data=csv_data,
                    file_name="primerscope_validation_results.csv",
                    mime="text/csv"
                )

# ==============================================================================
# TAB 2: PHYLOGENY
# ==============================================================================
with tab_phylo:
    st.subheader("🌳 標的配列の分子系統樹解析")
    st.markdown("標的配列群のアライメント距離を計算し、近隣結合法（Neighbor-Joining）または UPGMA 法により系統樹を構築します。")

    tree_method = st.radio("系統樹構築手法", ["Neighbor-Joining (NJ法)", "UPGMA法"], horizontal=True)
    dist_model = st.selectbox("遺伝的距離モデル", ["identity", "blastn", "transversion"])

    btn_tree = st.button("🌲 系統樹を構築する", type="primary")

    if btn_tree:
        # Parse FASTA sequences
        records = []
        cur_h, cur_s = None, []
        for line in targets.strip().splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith(">"):
                if cur_h:
                    records.append(SeqRecord(Seq("".join(cur_s)), id=cur_h, description=""))
                cur_h = line[1:].split()[0]
                cur_s = []
            else:
                cur_s.append(line)
        if cur_h:
            records.append(SeqRecord(Seq("".join(cur_s)), id=cur_h, description=""))

        if len(records) < 2:
            st.warning("系統樹を構築するには2配列以上が必要です。")
        else:
            with st.spinner("多重配列整列・距離行列計算・系統樹構築中..."):
                try:
                    # Pad to equal length for basic alignment if necessary
                    max_len = max(len(r.seq) for r in records)
                    padded_records = []
                    for r in records:
                        s = str(r.seq).ljust(max_len, "-")
                        padded_records.append(SeqRecord(Seq(s), id=r.id, description=""))

                    alignment = MultipleSeqAlignment(padded_records)
                    calculator = DistanceCalculator(dist_model)
                    dm = calculator.get_distance(alignment)

                    method_key = "nj" if "NJ" in tree_method else "upgma"
                    constructor = DistanceTreeConstructor(calculator, method=method_key)
                    tree = constructor.build_tree(alignment)
                    tree.ladderize()

                    # Render ASCII & Matplotlib Tree
                    st.success("✅ 系統樹の構築が完了しました！")

                    col_t1, col_t2 = st.columns([1, 1])

                    with col_t1:
                        st.markdown("##### 🧬 Newick 形式フォーマット")
                        newick_io = io.StringIO()
                        Phylo.write(tree, newick_io, "newick")
                        newick_str = newick_io.getvalue().strip()
                        st.code(newick_str, language="text")

                        st.download_button(
                            "📥 Newick ファイル (.nwk) をダウンロード",
                            data=newick_str,
                            file_name="tree.nwk",
                            mime="text/plain"
                        )

                    with col_t2:
                        st.markdown("##### 🌲 テキスト系統樹 (アスキー表示)")
                        ascii_io = io.StringIO()
                        Phylo.draw_ascii(tree, file=ascii_io)
                        st.code(ascii_io.getvalue(), language="text")

                    # Distance Matrix Heatmap
                    st.markdown("##### 📏 遺伝的距離行列 (Distance Matrix)")
                    names = dm.names
                    matrix_data = [[round(float(dm[i, j]), 4) for j in range(len(names))] for i in range(len(names))]
                    fig = px.imshow(
                        matrix_data,
                        x=names,
                        y=names,
                        color_continuous_scale="Viridis",
                        title="ペアワイズ遺伝的距離ヒートマップ",
                        text_auto=True
                    )
                    st.plotly_chart(fig, use_container_width=True)

                except Exception as e:
                    st.error(f"系統樹構築エラー: {str(e)}")

# ==============================================================================
# TAB 3: USER GUIDE
# ==============================================================================
with tab_guide:
    st.markdown("""
    ### 📖 PrimerScope プラットフォームについて

    PrimerScope は、ウイルスや細菌の多様な変異株に対する **PCRプライマー・プローブの適合性・増幅効率（In-silico PCR）** を高精度に評価し、
    **系統樹解析** と連動してプライマーのカバー率を可視化するバイオインフォマティクスツールです。

    #### 主な機能
    1. **In-silico PCR シミュレーション**:
       - 熱力学的最近接塩基対法（Nearest-Neighbor法）による Tm 値の精密計算（塩濃度・オリゴ濃度補正対応）。
       - 3'末端側の重要ミスマッチの重み付け判定（伸長阻害リスクの評価）。
       - ヘアピン構造・自己ダイマー（ホモダイマー）リスクの自動検出。
    2. **分子系統樹解析 (Phylogeny)**:
       - 塩基置換モデルに基づく遺伝的距離行列の生成。
       - 近隣結合法（Neighbor-Joining）および UPGMA 法による分子系統樹の自動クラスタリング。
    3. **プリセットデータセット**:
       - SARS-CoV-2 Spike RBD 変異株（Wuhan, Alpha, Beta, Delta, Omicron 各株）。
       - 各種 β-ラクタマーゼ耐性遺伝子群。
    """)
