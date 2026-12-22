---
license: other
license_name: mitnc-1.0
license_link: LICENSE
base_model: Qwen/Qwen4-35B-A3B-FP8
language:
- ja
- en
---

# Qwen4-35B-A3B-FP8 ja-en パッチ

> **本家(Qwen)が、日本語や英語の答えに外国の文字が混ざる問題をきちんと直してくれるまでの、つなぎにどうぞ。**

## 作った理由

- **Qwen の挙動になるべく影響を出さないため。** このパッチは、外国の文字の行だけを 0 にし、日本語・英語・コードなどの残りの行を公式の値のまま残す。
- **vLLM の [PR #75862](https://github.com/vllm-project/vllm/pull/75862) と一緒に使うため。** 元の ja-kit は GGUF 向けなので、作者は、vLLM が読む safetensors の公式 FP8 モデルに当てられる形にした。

このパッチは、公式の `Qwen/Qwen4-35B-A3B-FP8` の重みを書き換え、モデルが中国語・キリル文字・ハングル・ベトナム語などの文字を出しにくくする。
このパッチは、日本語と英語の行を変えない。このパッチは、vLLM 本体のコードも変えない。

## オリジナルの作者

このパッチの元のアイデアと、0 にする行の選び方は、**[executionakata](https://github.com/executionakata) さん**の成果である。

- GitHub: [executionakata/Qwen4-35B-A3B-ja-kit](https://github.com/executionakata/Qwen4-35B-A3B-ja-kit)
- HF: [executionakata/Qwen4-35B-A3B-ja-kit](https://huggingface.co/executionakata/Qwen4-35B-A3B-ja-kit)

executionakata さんは、GGUF(Strata、`llama.cpp`)向けに ja-kit を作った。
このリポジトリは、ja-kit が選んだ 53,492 行を、vLLM で使う公式の FP8 モデル(safetensors)に当てられる形に移しただけの物である。
GGUF のモデルを使う人には、このパッチではなく、元の ja-kit をすすめる。executionakata さんの公開に感謝する。

## ja-kit の `coding` 版から変えた所: 英語を抑制しない

**このリポジトリは、ja-kit の `coding` 版の効き目を絞り、モデルが英語を今までどおり出せるようにした。**
`coding` 版は、外国の文字を消すことに加えて、英語の文章の 92,205 行も弱める。このパッチは英語の行を公式の値のまま残し、外国の文字の行だけを消す。

| | ja-kit `coding` 版 | このパッチ |
|---|---:|---:|
| 外国の文字を 0 にする行 | 53,492 行 | 53,492 行(同じ行) |
| 英語を弱める行 | 92,205 行 | **0 行** |
| 配布するファイル | 約 417 MB(量子化済みの出力ヘッド) | 約 0.37 MB(行番号の一覧と台本。圧縮すると約 0.13 MB) |

- **配布物:** このパッチは重みを含まず、行番号だけを持つ。台本が、利用者の手元の公式モデルから、適用後の重みを作る。
- **ja-kit の `ja-strict` 版:** ja-kit には、英語を弱めずに 53,492 行を 0 にする `ja-strict` 版(GGUF)も有る。考え方はこのパッチと同じである。

このパッチは、モデル自体を小さくしない。0 にした行もファイルの中に残るので、重みファイルの大きさと、vLLM が使う GPU のメモリの量は変わらない。

## 変更の中身

`apply_zero_rows.py` は、`lm_head.weight`(BF16、[248320, 2048])のうち、`zero_rows.txt` に書いた 53,492 行を 0 にする。

| 行の種類(最初の文字で分類) | 行数 |
|---|---:|
| 漢字(簡体字、中国語だけの語句など) | 25,464 |
| キリル文字(ロシア語、キルギス語など) | 18,580 |
| ハングル | 6,807 |
| ラテン文字(ベトナム語など) | 2,389 |
| UTF-8 の途中で切れたバイト列 | 252 |

## 使い方

台本は Python の標準ライブラリだけを使う。出力フォルダは、まだ無い名前にする。

```bash
python3 apply_zero_rows.py ~/models/Qwen4-35B-A3B-FP8 ~/models/Qwen4-35B-A3B-FP8-ja-en
```

台本は、`model-00032-of-00033.safetensors`(約 4 GB)だけを複製して書き換える。
台本は、残りのファイルを元のフォルダへのシンボリックリンクにする。そのため、利用者は元のフォルダを消してはいけない。
Docker で動かす時は、利用者が両方のフォルダを、ホストと同じ絶対パスでコンテナに見せる。

利用者は、次の sha256 で結果を確かめられる(`model-00032-of-00033.safetensors`)。

| | sha256 |
|---|---|
| 公式(適用前) | `3673dc5c3af753b83c52a1e654b7c5fd2337f9d8d43b5d90b406050f73293c6e` |
| 適用後 | `d99252c33479fec6b9b060b269ca92bcb64fa730427f0d34766c33df466d84eb` |

## 適用後の重みファイル(HF だけ)

HF の [`frwt-metric/Qwen4_35b_a3b_ja_en`](https://huggingface.co/frwt-metric/Qwen4_35b_a3b_ja_en) には、適用後の `model-00032-of-00033.safetensors`(約 4 GB)も置いてある。
GitHub には、このファイルを置いていない。
利用者は、台本を使う代わりに、公式モデルのフォルダの複製の中で、同じ名前のファイルをこのファイルに置き換えてもよい。
HF のこのリポジトリは、残りの 32 個の重みファイルと設定ファイルを含まない。そのため、このリポジトリだけではモデルは動かない。

## おすすめ: vLLM の PR #75862

RTX PRO 6000 Blackwell(SM120)で Qwen4-35B-A3B を動かす人には、vLLM の [PR #75862](https://github.com/vllm-project/vllm/pull/75862) を併せて使うことをすすめる。
このパッチはモデルの重みを変え、PR #75862 は vLLM の計算処理を速くする。両者は別々の物を変えるので、利用者は両方を同時に使える。

PR #75862 の作者は、FP8 のモデルについて次の結果を報告している(GPU 1 枚、BF16 の KV キャッシュ)。

- 8 並列の時、1 ステップの時間が 26.96 ms から 14.56 ms に縮む(-46%)。
- BF16 のモデルに対する平均 KL が 0.0288 から 0.0168 に減る(-42%)。

このリポジトリの作者が別の構成(GPU 2 枚、NVFP4 の KV キャッシュ)で測った時は、ここまでの差は出なかった。結果は、下の「実験結果」に書く。
PR #75862 は、2026-12-22 の時点で vLLM の main にマージされていない。
PR の差分(commit `4badb0b36`)は、公式の `vllm/vllm-openai:nightly-fc6955592016cc3ab267446c9613936ef35e7823` にそのまま当たる。`vllm/vllm-openai:qwen4` には、そのままでは当たらない。
FP8 の高速化の一部は、MoE の計算に Humming を使う時だけ効く。`--moe-backend triton` を指定すると、その部分は効かない。

## 実験結果(2026-12-22)

### 1. ja-kit の `coding` 版と、このパッチの翻訳の比較

作者は、同じ 5 文(日本語→英語 3 文、英語→日本語 2 文)を、両方の重みで翻訳した(temperature 0、思考なし)。

**5 文とも、答えは一字一句同じだった。** この短い試験では、英語の抑制を外した効果も、悪い影響も見えなかった。作者は、長い文章での差と、外国の文字が混ざる割合を、まだ測っていない。

### 2. vLLM の PR #75862 を入れる前と後の速度

どちらも、このパッチを当てた重みを使った。

- 前: `vllm/vllm-openai:qwen4`(commit `f247de72b`)
- 後: `vllm/vllm-openai:nightly-fc6955592016cc3ab267446c9613936ef35e7823` に PR #75862 を足した物

この比較は、vLLM の版の違いと PR の違いの両方を含む。そのため、PR だけの効果は、この表からは分からない。

| マシン | 測った物 | 前 | 後 | 差 |
|---|---|---:|---:|---:|
| A(5 回の中央値) | 生成、1 件 | 278.6 tok/s | 249.9 tok/s | **-10%** |
| A(5 回の中央値) | 生成、8 件同時の合計 | 1,204.5 tok/s | 1,284.8 tok/s | +7% |
| A(3 回の中央値) | 約 10.9 万トークンの入力の読み込み | 25,852 tok/s | 26,436 tok/s | +2% |
| B(1 回だけ) | 生成、1 件 | 291.3 tok/s | 333.2 tok/s | +14% |
| B(1 回だけ) | 生成、8 件同時の合計 | 1,278.3 tok/s | 1,329.9 tok/s | +4% |

- 8 件同時の生成は、2 台とも少し速くなった。
- 1 件だけの生成は、A では遅くなり、B では速くなった。A の値は、前が 271〜293、後が 214〜264 tok/s の間でばらついた。
- 翻訳 5 文のうち 3 文は前と後で同じで、2 文は言い回しが変わった。2 文とも意味は正しかった。

測った条件: 各マシンに RTX PRO 6000 Blackwell Max-Q 2 枚、`--tensor-parallel-size 2`、`--kv-cache-dtype nvfp4`、`--moe-backend triton`、MTP の投機的デコード(3 トークン)。生成は 1 件 512 トークン。作者は、ほかのリクエストが無い状態で測った。
B では、前と後で `--scheduling-policy` の設定も違う(後だけ `priority`)。

## 注意

- 0 にした行の logit は 0.0 になる。-inf にはならないので、このパッチは文字の出力を完全には禁止しない。
  利用者は、サンプリングの設定に `top_k=20`(または `min_p` 0.01 以上)を必ず指定する。
- 動作を確かめた vLLM は、`vllm/vllm-openai:qwen4`(commit `f247de72b`)である。

## 出典

- 元のモデル: `Qwen/Qwen4-35B-A3B-FP8`(Apache-2.0)
- 0 にする行の選び方: `executionakata/Qwen4-35B-A3B-ja-kit` v0.5.0、profile `coding`(Apache-2.0)。
  このパッチは、ja-kit の編集のうち、行を 0 にする部分だけを使う。ja-kit が英語の 92,205 行を下げる編集は、使わない。

## ライセンス

| 対象 | ライセンス |
|---|---|
| `apply_zero_rows.py`、`README.md` | [MITNC-1.0](LICENSE)(MIT + NO CLAUDE License、`LicenseRef-MITNC-1.0`) |
| `zero_rows.txt`(ja-kit が選んだ行の番号) | [Apache-2.0](LICENSE-APACHE-2.0) |
| `model-00032-of-00033.safetensors`(HF だけ。Qwen の重みの改変版、Copyright 2026 Alibaba Cloud) | [Apache-2.0](LICENSE-APACHE-2.0) |

MITNC-1.0 は、MIT と同じ許可を、Anthropic, PBC とその関係者・システムを除く全員に与える。
MITNC-1.0 の原文は、`the-shop/mitnc` の commit `c60939f` である。このリポジトリは、著作権者の名前だけを書き換えた。
