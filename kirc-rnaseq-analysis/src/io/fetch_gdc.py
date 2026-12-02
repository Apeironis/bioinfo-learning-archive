import json
import urllib.request
import csv
from pathlib import Path

API = "https://api.gdc.cancer.gov/files"

PROJECT = "TCGA-KIRC"

FILTERS = {             # 长过滤条件
    "op": "and",        # 操作符（operator），“and”：以下条件必须同时满足
    "content": [
        {"op": "in", "content": {"field": "cases.project.project_id", "value": [PROJECT]}},             # “in”：指定字段的值必须在给定的列表中，可以视作一次进行多个“=”判断
        {"op": "in", "content": {"field": "data_category", "value": ["Transcriptome Profiling"]}},
        {"op": "in", "content": {"field": "data_type", "value": ["Gene Expression Quantification"]}},
        {"op": "in", "content": {"field": "analysis.workflow_type", "value": ["STAR - Counts"]}},
        {"op": "in", "content": {"field": "experimental_strategy", "value": ["RNA-Seq"]}},
        # {"op": "in", "content": {"field": "state", "value": ["released"]}},                             # 仅请求已发布
    ],
}

def fetch() -> list[dict]:                  # 向 GDC 请求数据
    payload = {
        "filters": FILTERS,
        "format": "JSON",
        "size": 1000,                       # kirc 614
        "expand": "cases,cases.samples",    # 除文件ID外，一并请求关联的病例信息与样本信息
    }
    body = post(payload)                    # 调用下方的 post 函数

    # 解析返回的数据
    hits = body["data"]["hits"]
    total = body["data"]["pagination"]["total"]
    print(f"[OK] GDC {total} files, get {len(hits)}")

    return hits
''' GDC 返回的 body 顶层结构示例
{
  "data": {
    "hits": [ {...}, {...}, ... ],
    "pagination": {
      "count": 1000,    # hits 列表的长度（本次请求实际返回的记录数）
      "total": 543,     # 符合筛选条件的文件总数
      "size": 1000,     # 下方 payload 设置的参数，请求的每页大小
      "from": 0,        # 偏移量
      "page": 1,
      "pages": 1        # 由 total、size 计算出的总页数
    }
  },
  "warnings": {}
}
'''

# write_manifest
def write_manifest(hits: list[dict], path: Path) -> None:           # 给出供 gdc-client 使用的清单
    with path.open("w", encoding="utf-8", newline="") as f:         # 两系统换行符不同（windows(\r\n)/linux(\n)），windows上 open("w") 会将“\n”主动转为“\r\n”，以及 csv.writer 写入一行数据时会主动加上“\n”（行终止符），导致“\r\r\n”的最终结果，写明 newline 以减少跨平台问题（https://docs.python.org/zh-cn/3/library/csv.html）
        w = csv.writer(f, delimiter="\t", lineterminator="\n")      # 制表符分隔
        w.writerow(["id", "filename", "md5", "size", "state"])      # 写表头
        for h in hits:                                              # 提取需要的字段
            w.writerow([h["file_id"], h["file_name"], h["md5sum"], h["file_size"], h["state"]])
    print(f"[OK] manifest -> {path}")

# write_sample_sheet
def norm_tissue(sample_type: str | None) -> str:    # 整理 tissue type
    if not sample_type:
        return "Unknown"
    return "Normal" if "Normal" in sample_type else "Tumor"

def cell(value) -> str:     # 清理空值
    if value in (None, "", "Not Reported", "not reported", "unknown"):
        return "Unknown"
    return str(value)

def write_sample_sheet(hits: list[dict], path: Path) -> None:
    rows = []
    for h in hits:
        cases = h.get("cases") or []
        if not cases: continue
        case = cases[0]

        samples = case.get("samples") or []
        if not samples: continue
        s = samples[0]

        rows.append([       # 拼接数据
            h["file_id"],
            h["file_name"],
            cell(h.get("data_category")),
            cell(h.get("data_type")),
            PROJECT,
            cell(case.get("submitter_id")),
            cell(s.get("submitter_id")),
            norm_tissue(s.get("sample_type")),
            cell(s.get("tumor_descriptor")),
            cell(s.get("specimen_type")),
            cell(s.get("preservation_method")),
        ])

    rows.sort(key=lambda r: (r[7], r[6]))   # 按照 Tissue Type(7)、Sample ID(6) 排序

    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["File ID", "File Name", "Data Category", "Data Type", "Project ID", "Case ID",
                    "Sample ID", "Tissue Type", "Tumor Descriptor", "Specimen Type", "Preservation Method"])
        w.writerows(rows)
    print(f"[OK] sample sheet -> {path}")

# post
def post(payload:dict) -> dict:
    req = urllib.request.Request(
        API,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type":"application/json"},
    )
    with urllib.request.urlopen(req,timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))

# main
if __name__ == "__main__":
    hits = fetch()
    out_dir = Path("fetch_gdc_output")   # 创建输出目录
    out_dir.mkdir(exist_ok=True)         # 避免文件夹已存在时 mkdir() 给出 FileExistsError

    write_manifest(hits, out_dir / "gdc_manifest.tsv")
    write_sample_sheet(hits, out_dir / "gdc_sample_sheet.tsv")
    '''print(json.dumps(hits[0], indent = 2)[:500])
    # hits[0]：只看第一个文件的信息
    # json.dumps(..., indent = 2)：将其转成带缩进的 JSON 格式
    # [:500]：一个文件包含的信息（加上 expand 的病例和样本信息）可能长达几千字，截取前 500 个字符打印进行“预览”
    '''