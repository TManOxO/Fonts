# 字體庫 · GitHub Pages 站

用一頁靜態網站把 repo 裡的字體整理成可瀏覽、可試打、可下載的字體庫。

- `index.html` 單檔、零依賴、零建置
- 依資料夾分類：`Chinese`、`TaobaoItems/zh-Hant`、`English`、`Symbol`（順序可改）
- 可即時輸入文字、調字級、依分類篩選、搜尋、下載原始字體檔
- 多語（繁中 / 簡中 / 英數 / 標點 / 易缺字）預覽範本

```
.
├── index.html               # 網站本體
├── manifest.json            # 字體清單（由 generate-manifest.py 產生）
├── generate-manifest.py     # 掃描資料夾 → manifest.json
├── split-ttc.py             # 把 .ttc 拆成 .ttf（華康系列常用）
├── .nojekyll                # 讓 Pages 跳過 Jekyll
├── .github/workflows/pages.yml
├── Chinese/                 # 分類資料夾（放 .ttf / .otf / .woff / .woff2）
├── TaobaoItems/zh-Hant/
├── English/
└── Symbol/
```

---

## 一、部署

### 方式 A：GitHub Actions（推薦，會自動更新清單）

1. 把整個資料夾內容放到 repo（根目錄）。
2. **Settings → Pages → Build and deployment → Source** 選 **GitHub Actions**。
3. push 到 `main`。workflow 會執行 `generate-manifest.py`、打包 `_site`、部署。

> 預設分支若是 `master`，把工作流程裡的 `branches: [main]` 改成 `master`。

### 方式 B：Branch 部署（不用 Actions）

1. **Settings → Pages → Source** 選 **Deploy from a branch**，分支 `main`、目錄 `/ (root)`。
2. 每次加減字體後，手動更新清單再 push：

```bash
python3 generate-manifest.py
git add -A && git commit -m "update fonts" && git push
```

`.nojekyll` 已放好，避免 Jekyll 忽略底線開頭的檔案。

---

## 二、加字體

1. 把字體檔丟進對應分類資料夾（沒有分類就直接放根目錄，會歸到「根目錄」）。
2. 重跑 `python3 generate-manifest.py`（方式 A 會在 push 後自動跑）。
3. 整理清單：

```bash
python3 generate-manifest.py --dry-run   # 先看清單與統計，不寫檔
```

輸出範例：

```
manifest.json：3 款字體 / 3 個分類 / 共 14.6 MB
  - Chinese: 1
  - English: 1
  - Symbol: 1
```

### 改分類順序

兩處要一起改，保持一致：

- `generate-manifest.py` 的 `ORDER = ["Chinese", "TaobaoItems/zh-Hant", "English", "Symbol"]`
- `index.html` 的 `GROUP_ORDER = ["Chinese","TaobaoItems/zh-Hant","English","Symbol"]`

沒列到的分類會排在最後、依名稱排序。

### 顯示名稱

`generate-manifest.py` 用檔名（去掉副檔名、`_` 換空白）當顯示名稱。想要中文名稱，直接改 `manifest.json` 裡的 `name`（下次重跑腳本會被覆蓋，所以要嘛改腳本、要嘛在 CI 之後手改）。

---

## 三、本機預覽

`file://` 直接開會被瀏覽器擋住字體載入，一定要開伺服器：

```bash
cd 這個資料夾
python3 -m http.server 8000
# 開 http://localhost:8000/
```

沒有 `manifest.json` 或內容是 `[]` 時，頁面會顯示空狀態；用頁面上的「載入本機資料夾」也可以不經伺服器直接預覽本機字體。

---

## 四、體積與授權

- GitHub Pages：**單檔上限 100 MB**、整站建議 **1 GB 以內**。中文字體一款 5–20 MB，很容易超，建議轉 woff2（通常小 50–70%）：

```bash
pip install fonttools brotli
python3 -m fontTools.ttLib.woff2 compress Chinese/your-font.ttf
rm Chinese/your-font.ttf
python3 generate-manifest.py
```

- 公開下載＝散布字體檔。OFL / Apache 2.0 可以；標示「免費商用」但**不授權轉發**的字體不要放上來。

---

## 五、.ttc 字體（華康系列必看）

`.ttc` 是「字型集合」（一個檔內含多個字型），瀏覽器的 `@font-face` / `FontFace` 支援很差，
網站會直接跳過它們，看起來就像「這批字體不見了」。

先拆成單一 `.ttf` 再放進來：

```bash
pip install fonttools brotli
python3 split-ttc.py Chinese --dry-run    # 先看會拆出什麼
python3 split-ttc.py Chinese              # 拆成 .ttf，原始 .ttc 保留
python3 split-ttc.py Chinese --woff2      # 想要小一點：拆完直接轉 .woff2
python3 generate-manifest.py
```

`.rar` 壓縮檔不是字體，也要先解壓再把裡面的字體放進來。

---

## 六、疑難排解

| 症狀 | 原因 / 解法 |
| --- | --- |
| Actions 紅色 X，卡在「整理要發佈的檔案」 | repo 少了 `.nojekyll`（隱藏檔容易被漏掉）。本版 workflow 已改成自動 `touch`，不會再掛 |
| Actions 成功但網址 404 | **Settings → Pages → Source** 沒選 **GitHub Actions**。`deploy-pages` 找不到 Pages 站就會失敗 |
| 部署失敗、log 提到超過上限 | 整站體積超過 1 GB，先只發佈部分分類（改 workflow 裡 `for d in ...` 那行） |
| 華康字體沒有出現 | 它們是 `.ttc`，用 `split-ttc.py` 拆成 `.ttf`（見第五節） |
| 頁面空白、沒有字體 | `manifest.json` 不存在或是 `[]`，跑 `generate-manifest.py` 再 push |
| 卡片顯示「載入失敗」 | 檔名大小寫、路徑與 manifest 不符，或檔案沒 commit 上去 |
| 中文顯示成系統字 | 那款字體沒有中文字集（純英文字體就會這樣），不是壞了 |
| 分類順序不對 | 同時改 `generate-manifest.py` 的 `ORDER` 與 `index.html` 的 `GROUP_ORDER` |
| 想換配色 | 改 `index.html` 最上方 `:root` 的 `--accent` / `--pink` |
