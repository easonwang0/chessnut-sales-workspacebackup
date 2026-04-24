import yaml
from google.ads.googleads.client import GoogleAdsClient

def main():
    yaml_path = "/root/.openclaw/workspace/google-ads.yaml"
    googleads_client = GoogleAdsClient.load_from_storage(path=yaml_path)
    ga_service = googleads_client.get_service("GoogleAdsService")
    customer_id = "2000510629"

    # Check new Air campaign structure
    query = """
        SELECT
            campaign.name,
            ad_group.name,
            ad_group.status,
            ad_group_criterion.keyword.text,
            ad_group_criterion.keyword.match_type,
            ad_group_criterion.status
        FROM ad_group_criterion
        WHERE campaign.name = 'Sales-Search-26-4-23-Air'
        AND ad_group_criterion.type = 'KEYWORD'
        ORDER BY ad_group.name, ad_group_criterion.keyword.match_type
    """

    request = googleads_client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id
    request.query = query
    response = ga_service.search(request)

    from collections import defaultdict
    ags = defaultdict(lambda: {"keywords": [], "status": ""})

    for row in response:
        ag_name = row.ad_group.name
        ag_status = row.ad_group.status.name
        keyword = row.ad_group_criterion.keyword.text
        match_type = row.ad_group_criterion.keyword.match_type.name
        kw_status = row.ad_group_criterion.status.name

        ags[ag_name]["status"] = ag_status
        ags[ag_name]["keywords"].append({"text": keyword, "match": match_type, "status": kw_status})

    print("=" * 90)
    print("🔍 Sales-Search-26-4-23-Air — Campaign 结构")
    print("=" * 90)

    for ag_name, data in sorted(ags.items()):
        print(f"\n📁 {ag_name} [{data['status']}]")
        for kw in data["keywords"]:
            status_icon = "✅" if kw["status"] == "ENABLED" else "⏸️"
            print(f"  {status_icon} [{kw['match']}] {kw['text']}")

    # Check negative keywords
    print("\n" + "=" * 90)
    print("检查否定关键词")
    print("=" * 90)

    query2 = """
        SELECT
            campaign.name,
            campaign_criterion.keyword.text,
            campaign_criterion.keyword.match_type,
            campaign_criterion.status
        FROM campaign_criterion
        WHERE campaign.name = 'Sales-Search-26-4-23-Air'
        AND campaign_criterion.type = 'KEYWORD'
        AND campaign_criterion.negative = TRUE
    """

    try:
        request2 = googleads_client.get_type("SearchGoogleAdsRequest")
        request2.customer_id = customer_id
        request2.query = query2
        response2 = ga_service.search(request2)

        print("Campaign-level 否定关键词:")
        for row in response2:
            kw = row.campaign_criterion.keyword.text
            match = row.campaign_criterion.keyword.match_type.name
            print(f"  [{match}] {kw}")
    except Exception as e:
        print(f"  ⚠️ 无法查询否定关键词: {e}")

    # Check ads
    print("\n" + "=" * 90)
    print("检查广告")
    print("=" * 90)

    query3 = """
        SELECT
            ad_group.name,
            ad_group_ad.status,
            ad_group_ad.ad.id
        FROM ad_group_ad
        WHERE campaign.name = 'Sales-Search-26-4-23-Air'
        AND ad_group_ad.status != 'REMOVED'
    """

    try:
        request3 = googleads_client.get_type("SearchGoogleAdsRequest")
        request3.customer_id = customer_id
        request3.query = query3
        response3 = ga_service.search(request3)

        ad_count = 0
        for row in response3:
            ad_count += 1
            status = row.ad_group_ad.status.name
            print(f"  AG: {row.ad_group.name} — Ad ID: {row.ad_group_ad.ad.id} — {status}")
        print(f"\n  总广告数: {ad_count}")
    except Exception as e:
        print(f"  ⚠️ 无法查询广告: {e}")

    # Check old Air campaigns - are keywords paused?
    print("\n" + "=" * 90)
    print("检查旧 Air Campaign 关键词是否已暂停")
    print("=" * 90)

    query4 = """
        SELECT
            campaign.name,
            ad_group.name,
            ad_group_criterion.keyword.text,
            ad_group_criterion.status
        FROM ad_group_criterion
        WHERE campaign.name = 'Sales-Search-Air/Plus-10.7'
        AND ad_group_criterion.type = 'KEYWORD'
        AND ad_group_criterion.status != 'REMOVED'
        LIMIT 20
    """

    try:
        request4 = googleads_client.get_type("SearchGoogleAdsRequest")
        request4.customer_id = customer_id
        request4.query = query4
        response4 = ga_service.search(request4)

        enabled_count = 0
        paused_count = 0
        for row in response4:
            status = row.ad_group_criterion.status.name
            if status == "ENABLED":
                enabled_count += 1
            else:
                paused_count += 1
        print(f"  Sales-Search-Air/Plus-10.7: ENABLED={enabled_count}, PAUSED={paused_count}")
    except Exception as e:
        print(f"  ⚠️ {e}")

if __name__ == "__main__":
    main()
