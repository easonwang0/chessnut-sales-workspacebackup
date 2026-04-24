import yaml
from google.ads.googleads.client import GoogleAdsClient

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    # Check all campaigns for go-related negative keywords
    query = """
        SELECT
            campaign.name,
            campaign_criterion.keyword.text,
            campaign_criterion.keyword.match_type,
            campaign_criterion.status,
            campaign_criterion.negative
        FROM campaign_criterion
        WHERE campaign_criterion.type = 'KEYWORD'
        AND campaign_criterion.negative = TRUE
        AND campaign.status != 'REMOVED'
        ORDER BY campaign.name
    """

    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query
    response = ga_service.search(request)

    from collections import defaultdict
    campaign_negatives = defaultdict(list)

    for row in response:
        name = row.campaign.name
        kw = row.campaign_criterion.keyword.text
        match = row.campaign_criterion.keyword.match_type.name
        status = row.campaign_criterion.status.name
        campaign_negatives[name].append({"kw": kw, "match": match, "status": status})

    # Check specifically for go-related negatives
    print("=" * 90)
    print("🔍 所有 Campaign 的否定关键词（含 go 相关）")
    print("=" * 90)

    go_terms = ['go', 'chessnut go', 'chestnut go', 'chesnut go']

    for name, negatives in sorted(campaign_negatives.items()):
        go_found = [n for n in negatives if any(g in n["kw"].lower() for g in go_terms)]
        if go_found:
            print(f"\n📁 {name}")
            for n in go_found:
                print(f"  [{n['match']}] {n['kw']} — {n['status']}")

    # Also show all negatives for reference
    print("\n\n" + "=" * 90)
    print("所有 Campaign 完整否定词列表")
    print("=" * 90)

    for name, negatives in sorted(campaign_negatives.items()):
        print(f"\n📁 {name} ({len(negatives)} 个否定词)")
        for n in negatives:
            print(f"  [{n['match']}] {n['kw']} — {n['status']}")

if __name__ == "__main__":
    main()
