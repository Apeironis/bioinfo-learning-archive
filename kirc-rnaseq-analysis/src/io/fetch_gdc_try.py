import json
# 发收请求时，将 python 的字典与 json 格式的字符串相转化
import urllib.request
# 构建和发送 HTTP 请求

API = "https://api.gdc.cancer.gov/files"
# 干净的目标地址

def post(payload:dict) -> dict:                             # 函数 post，接收一个字典 payload（上传的过滤条件），并返回一个字典（服务器返回的结果）
    req = urllib.request.Request(                           # 创建一个 Request 对象
        API,                                                # 目标 URL
        data=json.dumps(payload).encode("utf-8"),           # 把数据放进请求体：先用 json.dumps() 把字典转成 json 字符串，再用 .encode("utf-8") 转成字节（HTTP 协议要求请求体必须是字节流）
        headers={"Content-Type":"application/json"},        # 向服务器注明请求体为 json 格式
    )
    with urllib.request.urlopen(req,timeout=120) as resp:   # urlopen 发送请求，timeout 报错时限，用 with 保证请求完成后网络连接自动安全关闭
        return json.loads(resp.read().decode("utf-8"))      # resp.read() 读取服务器返回的原始字节数据，.decode("utf-8") 解码成字符串，json.loads() 把字符串变回 Python 字典

if __name__ == "__main__":
    result = post({})
    print("A")              # 占位
    print(result.keys())    # 结果

# urllib是什么？🤔