#!/usr/bin/env python3
"""
Amazon SP-API Sales Data Puller
拉取指定站点、指定时间范围的订单/销售数据
支持 NA (US/CA/MX) 和 EU (UK/DE/FR/IT/ES/PL/NL/SE/BE/IE/SA/AE/TR) 市场
"""

import requests
import json
import csv
import os
import time
from datetime import datetime, timedelta, timezone
from typing import Optional

# ============== 配置 ==============
CLIENT_ID = "REDACTED_AMAZON_CLIENT_ID"
CLIENT_SECRET = "REDACTED_AMAZON_CLIENT_SECRET"

REFRESH_TOKENS = {
    "na": "REDACTED_AMAZON_REFRESH_TOKEN-1IQun_dIsDlGb3wkFcgjhm1fpuoS_dawT3oBHC420F6EvMgipejt6N7O06ZHl5xtHlyXlIbpTnDZuPkZwaEo8XqopJPtlHmLT_U0ENSbrmAHfIiQpCnrLSPEtNafFQCyR1NQNWNpvuPTG6xeRbSL7u06eDDmwGDt16bUbuYo-zOAJA05HhGgBRwXxx892zlY34lN-WQRpBaQFAlNc5oxwJxYiTFUN-KeoN3mp9h0ef6J9hZakHRUANa3LoxXR-6hfQgF1tKq8kcrhMgzEx2TzpPmaugXU6KVtn11DHUGJPGbEwmVPiav1UKHXKNW7ny7rqlKmF4oc6n2",
    "eu": "REDACTED_AMAZON_REFRESH_TOKEN-YVE_fLerQZrqEcu2YKtcbIvRFypI2M0mE_XDik52rxha6IeUSKIMqbX1eB6EItlHN8gQJ-WK1MmFaLYfO_814S6V3eIncfzGebpcdbMgoejwzGEOkZ1U1C55yNgJzecRXi2yYNVfvTnhJPBi_IPTfp6AaphoWQPzryip1Dj_duPSj3rEQhwGe3NDdo9TBQofyVezor01IgL9v_toIJra876ZvN8A39b_sP0l9TzK0jujHd6IPV2AeRxOq3dEQ2Ml1vtG-bgZm_WSCvKMYN5Lc",
}

# 站点配置: marketplace_id -> (region, endpoint, marketplace_id)
MARKETPLACES = {
    # NA
    "US": {"region": "na", "id": "ATVPDKIKX0DER", "endpoint": "https://sellingpartnerapi-na.amazon.com"},
    "CA": {"region": "na", "id": "A2EUQ1WTGCTBG2", "endpoint": "https://sellingpartnerapi-na.amazon.com"},
    "MX": {"region": "na", "id": "A1AM78C64UM0Y8", "endpoint": "https://sellingpartnerapi-na.amazon.com"},
    # EU
    "UK": {"region": "eu", "id": "A1F83G8C2ARO7P", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
    "DE": {"region": "eu", "id": "A1PA6795UKMFR9", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
    "FR": {"region": "eu", "id": "A13V1IB3VIYZZH", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
    "IT": {"region": "eu", "id": "APJ6JRA9NG5V4", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
    "ES": {"region": "eu", "id": "A1RKKUPIHCS9HS", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
    "NL": {"region": "eu", "id": "A1805IZSGTT6HS", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
    "SE": {"region": "eu", "id": "A2NODRKZP88ZB9", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
    "PL": {"region": "eu", "id": "A1C3SOZRAR31R", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
    "BE": {"region": "eu", "id": "AMEN7PMS3EDWL", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
    "IE": {"region": "eu", "id": "A28R8C7NBKEWEA", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
    "TR": {"region": "eu", "id": "A33AVAJ2PDY3EV", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
    "SA": {"region": "eu", "id": "A17E79C6D8DWNP", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
    "AE": {"region": "eu", "id": "A2VIGQ35RCS4UG", "endpoint": "https://sellingpartnerapi-eu.amazon.com"},
}

# ============== Token 管理 ==============
class TokenManager:
    def __init__(self):
        self._tokens = {}  # region -> {"access_token": ..., "expires_at": ...}

    def get_access_token(self, region: str) -> str:
        if region in self._tokens:
            tok = self._tokens[region]
            if tok["expires_at"] > time.time() + 60:
                return tok["access_token"]

        refresh_token = REFRESH_TOKENS[region]
        resp = requests.post("https://api.amazon.com/auth/o2/token", data={
            "grant_type": "refresh_token",
            "refresh_token": refresh_token,
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
        })
        resp.raise_for_status()
        data = resp.json()
        self._tokens[region] = {
            "access_token": data["access_token"],
            "expires_at": time.time() + data.get("expires_in", 3600),
        }
        print(f"  [Token] {region.upper()} token refreshed, expires in {data.get('expires_in', 3600)}s")
        return self._tokens[region]["access_token"]


token_mgr = TokenManager()


# ============== SP-API 请求 ==============
def sp_api_request(method: str, path: str, marketplace: str, params: dict = None, json_body: dict = None) -> dict:
    mp = MARKETPLACES[marketplace]
    token = token_mgr.get_access_token(mp["region"])
    url = f"{mp['endpoint']}{path}"
    headers = {
        "x-amz-access-token": token,
        "Accept": "application/json",
    }
    if params is None:
        params = {}
    params["MarketplaceIds"] = mp["id"]

    resp = requests.request(method, url, headers=headers, params=params, json=json_body)

    # 处理限流
    if resp.status_code == 429:
        retry_after = int(resp.headers.get("Retry-After", 30))
        print(f"  [RateLimit] 等待 {retry_after}s 后重试...")
        time.sleep(retry_after)
        return sp_api_request(method, path, marketplace, params, json_body)

    resp.raise_for_status()
    return resp.json()


# ============== 方法1: Orders API（实时拉取订单）=============
def fetch_orders(marketplace: str, created_after: str, created_before: str, max_results: int = 100) -> list:
    """
    通过 Orders API 拉取订单
    created_after/before: ISO 8601 格式, e.g. "2024-01-01T00:00:00Z"
    注意: Orders API 最多只能查 30 天内的数据，需要分段拉取
    """
    all_orders = []
    next_token = None

    while True:
        params = {
            "CreatedAfter": created_after,
            "CreatedBefore": created_before,
            "MaxResultsPerPage": max_results,
            "OrderStatuses": "Shipped,Pending,Unshipped,PartiallyShipped,InvoiceUnconfirmed,Canceled",
        }
        if next_token:
            params["Action"] = "ListOrders"
            params["NextToken"] = next_token
            # NextToken 时移除其他参数
            path = "/orders/v0/orders"
            mp = MARKETPLACES[marketplace]
            token = token_mgr.get_access_token(mp["region"])
            url = f"{mp['endpoint']}{path}"
            headers = {
                "x-amz-access-token": token,
                "Accept": "application/json",
            }
            params = {"MarketplaceIds": mp["id"], "NextToken": next_token}
            resp = requests.get(url, headers=headers, params=params)
            if resp.status_code == 429:
                time.sleep(int(resp.headers.get("Retry-After", 30)))
                resp = requests.get(url, headers=headers, params=params)
            data = resp.json()
        else:
            data = sp_api_request("GET", "/orders/v0/orders", marketplace, params)

        orders = data.get("payload", {}).get("Orders", [])
        all_orders.extend(orders)
        print(f"    拉取 {len(orders)} 条订单 (累计 {len(all_orders)})")

        next_token = data.get("payload", {}).get("NextToken")
        if not next_token:
            break

        # 控制速率
        time.sleep(1)

    return all_orders


# ============== 方法2: Reports API（批量拉取历史数据）=============
def request_report(marketplace: str, report_type: str, start_date: str, end_date: str) -> str:
    """
    请求一个报告，返回 reportId
    report_type: GET_FLAT_FILE_ALL_ORDERS_DATA_BY_ORDER_DATE_GENERAL
    start_date/end_date: ISO 8601
    """
    body = {
        "reportType": report_type,
        "marketplaceIds": [MARKETPLACES[marketplace]["id"]],
        "dataStartTime": start_date,
        "dataEndTime": end_date,
    }
    data = sp_api_request("POST", "/reports/2021-06-30/reports", marketplace, json_body=body)
    report_id = data.get("reportId")
    print(f"  [Report] {marketplace} report requested: {report_id}")
    return report_id


def wait_for_report(marketplace: str, report_id: str, max_wait: int = 600) -> str:
    """等待报告完成，返回 documentId"""
    start = time.time()
    while time.time() - start < max_wait:
        data = sp_api_request("GET", f"/reports/2021-06-30/reports/{report_id}", marketplace)
        status = data.get("processingStatus")
        if status == "DONE":
            return data.get("reportDocumentId")
        elif status in ("FATAL", "CANCELLED"):
            raise Exception(f"Report {report_id} failed: {status}")
        print(f"  [Report] status={status}, waiting...")
        time.sleep(15)
    raise TimeoutError(f"Report {report_id} timed out")


def download_report(marketplace: str, document_id: str) -> str:
    """下载报告内容"""
    mp = MARKETPLACES[marketplace]
    token = token_mgr.get_access_token(mp["region"])
    url = f"{mp['endpoint']}/reports/2021-06-30/documents/{document_id}"
    headers = {"x-amz-access-token": token}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    doc_info = resp.json()
    report_url = doc_info.get("url")

    # 下载实际文件
    report_resp = requests.get(report_url)
    report_resp.raise_for_status()
    return report_resp.text


# ============== 主逻辑 ==============
def pull_orders_by_segments(marketplace: str, start_date: str, end_date: str) -> list:
    """
    按 30 天分段拉取订单数据
    """
    all_orders = []
    start = datetime.fromisoformat(start_date.replace("Z", "+00:00"))
    end = datetime.fromisoformat(end_date.replace("Z", "+00:00"))

    current = start
    while current < end:
        seg_end = min(current + timedelta(days=30), end)
        after = current.strftime("%Y-%m-%dT00:00:00Z")
        before = seg_end.strftime("%Y-%m-%dT23:59:59Z")
        # Amazon 要求 CreatedBefore 必须比当前时间早至少2分钟
        now_utc = datetime.now(timezone.utc)
        if seg_end >= now_utc - timedelta(minutes=2):
            before = (now_utc - timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        print(f"  [Orders] {marketplace}: {after} → {before}")
        orders = fetch_orders(marketplace, after, before)
        all_orders.extend(orders)
        current = seg_end + timedelta(days=1)
        time.sleep(1)  # 段间延迟

    return all_orders


def pull_report(marketplace: str, start_date: str, end_date: str) -> str:
    """通过 Reports API 拉取完整的订单数据"""
    report_type = "GET_FLAT_FILE_ALL_ORDERS_DATA_BY_ORDER_DATE_GENERAL"
    print(f"  [Report] {marketplace}: requesting {start_date} → {end_date}")
    report_id = request_report(marketplace, report_type, start_date, end_date)
    doc_id = wait_for_report(marketplace, report_id)
    content = download_report(marketplace, doc_id)
    return content


def save_orders_csv(orders: list, marketplace: str, output_dir: str):
    """保存订单到 CSV"""
    if not orders:
        print(f"  [Save] {marketplace}: 无数据")
        return

    filepath = os.path.join(output_dir, f"{marketplace}_orders.csv")
    # 收集所有字段
    all_keys = set()
    for o in orders:
        all_keys.update(o.keys())
    all_keys = sorted(all_keys)

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=all_keys, extrasaction="ignore")
        writer.writeheader()
        for o in orders:
            # 扁平化嵌套字段
            flat = {}
            for k, v in o.items():
                if isinstance(v, (dict, list)):
                    flat[k] = json.dumps(v)
                else:
                    flat[k] = v
            writer.writerow(flat)

    print(f"  [Save] {marketplace}: {len(orders)} 条 → {filepath}")


def save_report_tsv(content: str, marketplace: str, output_dir: str):
    """保存 Report TSV 到 CSV"""
    if not content.strip():
        print(f"  [Save] {marketplace}: 无数据")
        return

    filepath = os.path.join(output_dir, f"{marketplace}_orders_report.csv")
    lines = content.strip().split("\n")
    if len(lines) < 2:
        print(f"  [Save] {marketplace}: 仅表头，无数据")
        return

    # TSV 转 CSV
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        reader = csv.reader(content.strip().splitlines(), delimiter="\t")
        writer = csv.writer(f)
        for row in reader:
            writer.writerow(row)

    print(f"  [Save] {marketplace}: {len(lines)-1} 条 → {filepath}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Amazon SP-API Sales Data Puller")
    parser.add_argument("--markets", nargs="+", default=None,
                        help="要拉取的站点 (default: all), e.g. US UK DE")
    parser.add_argument("--start", type=str, default=None,
                        help="开始日期 YYYY-MM-DD (default: 2年前)")
    parser.add_argument("--end", type=str, default=None,
                        help="结束日期 YYYY-MM-DD (default: 今天)")
    parser.add_argument("--method", choices=["orders", "report"], default="report",
                        help="拉取方式: orders=Orders API分段拉, report=Reports API批量拉 (default: report)")
    parser.add_argument("--output", type=str, default="./sales_data",
                        help="输出目录 (default: ./sales_data)")
    args = parser.parse_args()

    # 默认时间范围: 过去两年
    end_date = args.end or datetime.utcnow().strftime("%Y-%m-%d")
    start_date = args.start or (datetime.utcnow() - timedelta(days=730)).strftime("%Y-%m-%d")

    markets = args.markets or list(MARKETPLACES.keys())

    os.makedirs(args.output, exist_ok=True)

    print(f"=" * 60)
    print(f"Amazon SP-API Sales Data Puller")
    print(f"时间范围: {start_date} → {end_date}")
    print(f"站点: {', '.join(markets)}")
    print(f"方式: {args.method}")
    print(f"输出: {args.output}")
    print(f"=" * 60)

    summary = {}

    for mp in markets:
        if mp not in MARKETPLACES:
            print(f"\n[SKIP] {mp} - 未知站点")
            continue

        print(f"\n{'='*40}")
        print(f"[{mp}] 开始拉取...")
        print(f"{'='*40}")

        try:
            if args.method == "orders":
                orders = pull_orders_by_segments(mp, f"{start_date}T00:00:00Z", f"{end_date}T23:59:59Z")
                save_orders_csv(orders, mp, args.output)
                summary[mp] = len(orders)
            else:
                content = pull_report(mp, start_date, end_date)
                save_report_tsv(content, mp, args.output)
                summary[mp] = len(content.strip().split("\n")) - 1 if content.strip() else 0

        except Exception as e:
            print(f"\n[ERROR] {mp}: {e}")
            summary[mp] = f"ERROR: {e}"

        # 站点间延迟，避免限流
        time.sleep(2)

    # 汇总
    print(f"\n{'='*60}")
    print(f"完成！汇总:")
    for mp, count in summary.items():
        print(f"  {mp}: {count} 条")
    print(f"文件保存在: {args.output}/")


if __name__ == "__main__":
    main()
