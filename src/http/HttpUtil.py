import os
import traceback

import requests


# 常见的 MSDK/营地登录态、签名或时间戳错误码；具体码以实际返回为准。
AUTH_RELATED_CODES = {10001, 10002, 10003, 10004, 10005, 401, 403}


def post_common(url, params, base_params):
    base_params.update(params)
    try:
        resp = requests.post(url, base_params, timeout=30)
        try:
            resp_json = resp.json()
        except ValueError:
            print(f"接口{url}返回非 JSON（HTTP {resp.status_code}）: {resp.text[:300]}")
            return None

        code = resp_json.get("returnCode")
        if code == 0:
            return resp_json

        msg = resp_json.get("returnMsg") or resp_json.get("message") or ""
        print(f"接口{url}业务失败: returnCode={code}, returnMsg={msg}")

        text = str(msg)
        if code in AUTH_RELATED_CODES or any(k in text for k in ("登录", "签名", "过期", "失效", "权限")):
            print(
                "提示：签到/营地任务连续失败时，通常是 MSDK 登录态、签名或时间戳过期；"
                "请重新抓包并更新 appid、msdkEncodeParam、openid、sig、timestamp、roleId。"
            )
        return None
    except Exception as e:
        print(f"接口{url}异常: {e}")
        traceback.print_exc()
        return None


def post_h5api(url, params):
    common_params = {
        "algorithm": "v2",
        "encode": "2",
        "source": "heping_yingdi",
        "version": "3.1.96i",
        "appid": os.environ["appid"],
        "msdkEncodeParam": os.environ["msdkEncodeParam"],
        "openid": os.environ["openid"],
        "sig": os.environ["sig"],
        "timestamp": os.environ["timestamp"],
        "roleId": os.environ["roleId"],
    }
    return post_common("https://c.gp.qq.com/gp/api/php" + url, params, common_params)


def post_api(url, params):
    common_params = {
        "gameId": "20004",
        "cGameId": "20004",
        "userId": os.environ["userId"],
        "token": os.environ["token"],
    }
    return post_common("https://formal.api.gp.qq.com" + url, params, common_params)
