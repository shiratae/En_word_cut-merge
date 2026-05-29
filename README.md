# En_word_cut-merge
英単語音源整理ツール

# English Vocabulary Audio Organizer

英単語帳のページ単位音源を、自動で「単語番号単位」「50単語区切り」などへ再構成するツールです。

GUI付きで、Python初心者でも扱いやすい構成になっています。

---

# Features

* ページ単位MP3を自動分割
* 英語 + 日本語を1単語として結合
* 単語番号で自動命名
* 50単語ごとに結合
* GUI操作対応
* 設定保存対応
* 分割異常検出ログ
* 例外単語（意味が複数ある単語）対応

---

# Requirements

* Python 3.10+
* ffmpeg
* pydub

---

# Installation

## 1. Python

Pythonをインストールしてください。

## 2. ffmpeg

FFmpegをインストールし、PATHへ追加してください。

Official site:

https://ffmpeg.org/

確認:

```bash
ffmpeg -version
```

## 3. Python Library

```bash
pip install pydub
```

---

# Folder Structure

```text
project/
├─ input/
│   ├─ p01.mp3
│   ├─ p02.mp3
│   └─ ...
├─ output/
├─ pages.csv
├─ exceptions.csv
├─ app.py
└─ settings.json
```

---

# pages.csv

各ページの開始番号と単語数を指定します。

```csv
filename,start_number,count
p01.mp3,1,10
p02.mp3,11,10
p03.mp3,21,7
```

| Column       | Description |
| ------------ | ----------- |
| filename     | MP3ファイル名    |
| start_number | 最初の単語番号     |
| count        | そのページの単語数   |

---

# exceptions.csv

意味が複数に分割される単語を指定します。

例:

```csv
word_number,parts
900,3
```

これは:

```text
900 英語
900 日本語①
900 日本語②
```

のような3チャンク構成を意味します。

通常単語は自動で2チャンク扱いされます。

---

# Usage

## Run

```bash
python app.py
```

---

# GUI Settings

| Setting  | Description |
| -------- | ----------- |
| 入力フォルダ   | 元MP3フォルダ    |
| 出力フォルダ   | 出力先         |
| CSVファイル  | pages.csv   |
| 最小無音(ms) | 無音判定長       |
| 無音判定(dB) | 無音しきい値      |
| 残す無音(ms) | 分割後に残す無音    |
| 結合単語数    | 50など        |

---

# Recommended Settings

音源の無音が約1秒の場合:

```text
最小無音(ms): 700
無音判定(dB): -40
残す無音(ms): 400
```

---

# Output Example

```text
501-550.mp3
551-600.mp3
601-650.mp3
```

---

# Troubleshooting

## ffmpeg not found

```text
'ffmpeg' is not recognized
```

FFmpegのPATH設定を確認してください。

---

## 分割がズレる

原因:

* 意味の間にも無音がある
* 分割不足
* 分割しすぎ

対策:

* 最小無音(ms)を調整
* exceptions.csvを使用

---

## 日本語が次単語へ混ざる

例:

```text
900 recession 後退
901 不況 ...
```

この場合:

```csv
word_number,parts
900,3
```

をexceptions.csvへ追加してください。

---

# Notes

このツールは「英単語 → 日本語」の規則的な単語帳音源を前提としています。

音源構造によっては設定調整が必要です。

---

# License

MIT License
