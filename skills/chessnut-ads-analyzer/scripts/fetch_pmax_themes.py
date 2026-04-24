import yaml
from google.ads.googleads.client import GoogleAdsClient
from collections import defaultdict

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    # Get all converting search terms from last 30 days
    query = """
        SELECT
            search_term_view.search_term,
            campaign.name,
            metrics.clicks,
            metrics.impressions,
            metrics.cost_micros,
            metrics.conversions,
            metrics.conversions_value
        FROM search_term_view
        WHERE segments.date BETWEEN '2026-03-25' AND '2026-04-23'
        AND metrics.conversions > 0
        AND metrics.cost_micros > 0
        ORDER BY metrics.conversions_value DESC
    """

    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query
    response = ga_service.search(request)

    # Aggregate by search term
    term_data = defaultdict(lambda: {"clicks": 0, "spend": 0, "conv": 0, "conv_val": 0, "campaigns": set()})

    for row in response:
        term = row.search_term_view.search_term.lower().strip()
        clicks = row.metrics.clicks
        spend = row.metrics.cost_micros / 1_000_000
        conv = row.metrics.conversions
        conv_val = row.metrics.conversions_value
        campaign = row.campaign.name

        d = term_data[term]
        d["clicks"] += clicks
        d["spend"] += spend
        d["conv"] += conv
        d["conv_val"] += conv_val
        d["campaigns"].add(campaign)

    # Sort by conversion value
    sorted_terms = sorted(term_data.items(), key=lambda x: x[1]["conv_val"], reverse=True)

    print("=" * 100)
    print("TOP 转化搜索词 (30天) — 用于 PMax 搜索主题")
    print("=" * 100)
    print(f"{'Search Term':<45} {'Conv':>6} {'ConvVal':>10} {'ROAS':>7} {'Clicks':>7}")
    print("-" * 100)

    for term, d in sorted_terms[:50]:
        roas = d["conv_val"] / d["spend"] if d["spend"] > 0 else 0
        print(f"{term:<45} {d['conv']:>5.1f}  ${d['conv_val']:>8.0f}  {roas:>5.1f}x  {d['clicks']:>5}")

    # Categorize terms
    print("\n" + "=" * 100)
    print("分类推荐 — PMax 搜索主题")
    print("=" * 100)

    categories = {
        "品牌词 (必填)": [],
        "产品词": [],
        "品类词": [],
        "竞品词": [],
        "功能词": [],
    }

    brand_words = ["chessnut", "chess nut", "chessnutech"]
    product_words = ["evo", "move", "go", "air", "pro", "chessnut evo", "chessnut move", "chessnut go", "chessnut air"]
    competitor_words = ["square off", "chessup", "chess up", "gochess", "go chess", "dgt"]
    category_words = ["smart chess", "electronic chess", "ai chess", "robot chess", "chess computer", "chess board that plays", "self playing chess", "auto chess"]
    feature_words = ["fide", "tournament", "bluetooth chess", "wifi chess", "chess app", "chess online"]

    for term, d in sorted_terms:
        term_lower = term
        if any(b in term_lower for b in brand_words):
            categories["品牌词 (必填)"].append((term, d))
        elif any(p in term_lower for p in product_words):
            categories["产品词"].append((term, d))
        elif any(c in term_lower for c in competitor_words):
            categories["竞品词"].append((term, d))
        elif any(f in term_lower for f in feature_words):
            categories["功能词"].append((term, d))
        elif any(c in term_lower for c in category_words):
            categories["品类词"].append((term, d))

    for cat, terms in categories.items():
        print(f"\n📌 {cat}")
        if not terms:
            print("  (无数据)")
        for term, d in terms[:8]:
            roas = d["conv_val"] / d["spend"] if d["spend"] > 0 else 0
            print(f"  {term:<40} Conv: {d['conv']:.1f} | ROAS: {roas:.1f}x")

if __name__ == "__main__":
    main()
