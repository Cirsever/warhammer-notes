# 战锤笔记

把 Notion 里与战锤（Warhammer 40k / Kill Team / 微缩模型涂装）相关的内容汇总成纯静态网页。

## 怎么看

线上地址：https://cirsever.github.io/warhammer-notes/

仓库已改为公开，并通过 GitHub Pages 从 `main` 分支根目录发布（本人 2026-12-09 确认网页可以公开）。推送到 `main` 后 Pages 会自动重新部署。

本地查看：在仓库根目录运行 `python3 -m http.server 8080`，再访问 `http://127.0.0.1:8080`。

## 结构

- `index.html`：首页（四块分区导航）
- `pages/`：各笔记页
- `assets/images/`：从 Notion 下载的图片（链接会过期，故本地化）
- `assets/files/`：PDF 等附件
- `assets/site.css` / `site.js`：样式与首页搜索

## 更新

告诉助手要改什么，由助手改文件并推送到本仓库的 `main` 分支，Pages 会自动更新。

整理日期以各页页脚为准。
