import os
import traceback

import requests


# 常见的 MSDK/营地登录态、签名或时间戳错误码；具体码以实际返回为准。
AUTH_RELATED_CODES = {10001, 10002, 10003, 10004, 10005, 401, 403}


CAMP_HEADERS = {
    "Content-Type": "application/x-www-form-urlencoded",
    "User-Agent": "Mozilla/5.0 (Linux; Android 10; ONEPLUS A6000) AppleWebKit/537.36",
    "Origin": "https://gp.qq.com",
    "Referer": "https://gp.qq.com/",
}


def post_common(url, params, base_params, headers=None):
    base_params.update(params)
    try:
        resp = requests.post(url, base_params, headers=headers, timeout=30)
        try:
            resp_json = resp.json()
        except ValueError:
            print(f"接口{url}返回非 JSON（HTTP {resp.status_code}）: {resp.text[:300]}")
            return None

        code = resp_json.get("returnCode")
        if code == 0:
            return resp_json

        msg = resp_json.get("returnMsg") or resp_json.get("message") or ""
        if code == -71003:
            # 今天已经签到过了：不算失败
            print(f"接口{url} 今日已签到（returnCode={code}）")
            return resp_json
        print(f"接口{url}业务失败: returnCode={code}, returnMsg={msg}")
        print("响应:", resp.text[:400])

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


def post_h5api(url, params, h5_base=True):
    """和平营地 H5 接口。

    2026-12 起旧的 appid/msdkEncodeParam/sig/timestamp 方案调写接口（签到、领奖）
    会一直返回 -71005 / -71501「请重试」；改用营地客户端登录态
    openId/gameOpenId/userId/token/seasonId 后恢复正常。
    """
    openid = os.environ.get("openid", "")
    common_params = {
        "openId": openid,
        "gameOpenId": openid,
        "userId": os.environ.get("userId", ""),
        "token": os.environ.get("token", ""),
        "seasonId": "0",
        "roleId": os.environ.get("roleId", "0") or "0",
        "count": "5",
        "gameId": "20004",
        "cGameId": "20004",
        "cCurrentGameId": "20004",
    }
    if h5_base:
        common_params.update({
            "algorithm": "v2",
            "encode": "2",
            "source": "heping_yingdi",
            "version": "3.1.96i",
        })
    return post_common("https://c.gp.qq.com/gp/api/php" + url, params, common_params, headers=CAMP_HEADERS)


def post_api(url, params):
    common_params = {
        "gameId": "20004",
        "cGameId": "20004",
        "userId": os.environ["userId"],
        "token": os.environ["token"],
    }
    return post_common("https://formal.api.gp.qq.com" + url, params, common_params)
