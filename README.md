# 万鱼图鉴

双击 `index.html` 即可打开（需要联网，照片从 iNaturalist 和维基共享资源实时加载）。

- `data.js`：物种名录、照片编号、作者、许可、主色与鲜艳度
- `images/`：首屏十张颜色图
- `tools/`：重新抓取名录用的脚本。依次运行 1 → 2 → 2b → 3 → 4（`python3 1_harvest.py 数据目录`，最后一步 `python3 4_build.py 数据目录 网站目录`；第 3 步需要 pillow 和 numpy）。数据目录里还要先放好 Wikidata 导出的 `wd.csv`、`zh.csv` 和 OpenCC 的 `TSCharacters.txt`（改名 `ts.txt`）。

照片版权归拍摄者所有，多数是 CC BY-NC 类许可：可以非商业展示并署名，不能商用。
