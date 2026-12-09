# 战锤笔记（私有）

把 Notion 里与战锤（Warhammer 40k / Kill Team / 微缩模型涂装）相关的内容汇总成纯静态网页。

## 怎么看

本仓库是 **private**。免费 GitHub 账号不能对私有仓库开启 GitHub Pages，所以不要指望用 `*.github.io` 在线访问。

推荐方式：

1. 在 GitHub 网页打开本仓库 → Code → Download ZIP
2. 解压后用浏览器直接打开根目录的 `index.html`
3. 或在本机克隆后：`python3 -m http.server 8080`（在仓库根目录），再访问 `http://127.0.0.1:8080`

## 结构

- `index.html`：首页（四块分区导航）
- `pages/`：各笔记页
- `assets/images/`：从 Notion 下载的图片（链接会过期，故本地化）
- `assets/files/`：PDF 等附件
- `assets/site.css` / `site.js`：样式与首页搜索

## 更新

告诉助手要改什么，由助手改文件并推送到本仓库。不要把仓库设为 public，也不要开启会公开内容的 Pages。

整理日期以各页页脚为准。
