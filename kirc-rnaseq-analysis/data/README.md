`gdc` 内文件为早期通过 GDC 门户获得，[fetch_gdc.py](../src/io/fetch_gdc.py) 为 manifest 与 sample sheet 的对应 API 下载脚本

##### 目录

| 路径                                     | 内容                                                     |
| ---------------------------------------- | ----------------------------------------------------------- |
| `gdc/gdc_manifest.2026-09-28.144933.txt` | 下载清单（614 个文件，gdc-client 格式，5 列） |
| `gdc/gdc_sample_sheet.2026-09-28.tsv`    | 文件 ID <-> 病例/样本/组织类型（11 列）            |
| `gdc/sample_info.json`                   | 原始 GDC API 记录                                         |
| `gdc/clinical/*.tsv`                     | 5 个临床表格（cart 导出）                             |
| `tcga-kirc/*`                            | 原始 STAR 计数文件                                        |
| `processed`                              | 衍生文件                                                  |