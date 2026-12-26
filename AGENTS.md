# TEAMS 每週學習追蹤與複習中心（專案操作規範）

本專案為靜態學習追蹤與錯題複習網站，部署於 GitHub Pages（`main` 分支根目錄）。支援於本機及 **Antigravity Remote（手機免開電腦）** 直接執行每週更新。

## 目錄結構
* `index.html`：主入口（含單週聚焦導覽、專注閱讀模式、護眼暖紙模式與 `🔄 更新` 按鈕）。
* `manifest.json`：歷週報告、講義與錯題索引。
* `trends.html`：跨週各科平均分數趨勢圖與錯題掌握進度總覽。
* `help.html`：NotebookLM 國中生複習專用 Prompt 指南。
* `build.py`：自動化建置腳本（將所有 `*_wrong*.md` 轉為預設遮蔽＋點擊自測的卡片式 HTML，為各科講義注入「🎯 考點挖空自測」與可打勾自我檢核，並同步 `manifest.json` 至 `index.html`）。
* `週報/`、`單週錯題/`、`國文/`、`英文/`、`數學/`、`社會/`、`自然/`：依類型／科目分類的歷週檔案（檔名皆以 `YYYY-MM-DD_` 開頭）。
* `.agents/skills/teams-weekly-review/SKILL.md`：每週 TEAMS 蒐集、同週增量合併與講義產出完整技能。

## 必守鐵則
1. **嚴格唯讀 TEAMS**：抓取資料時絕不作答、不補考、不更動任何學生狀態。
2. **去識別化**：本 Repo 為公開 GitHub Pages，**絕對禁止**在任何檔案中寫入學生真實姓名、補習班帳號或密碼。
3. **一週一份（增量合併）**：同一週重複執行時，先比對既有紀錄，僅抓取新增測驗並合併至當週檔案，重新統整週報與講義，不重複建立新週次。
4. **建置與發佈**：每次修改或新增內容後，務必執行 `python3 build.py`（Windows 為 `python build.py`），驗證去識別化與完整性無誤後，直接 `git add .`、`git commit`、`git push origin main`。
