#!/usr/bin/env python3
"""
Google Ads Skill - 主入口脚本
提供命令行界面
"""

import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

# 添加脚本目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from config import get_config, Config
from scripts.google_ads_client import create_client, GoogleAdsClientWrapper
from analyzer import analyze_performance, get_recommendations
from notifier import create_notification_manager, create_monitor


def setup_logging(level: str = 'INFO'):
    """设置日志"""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


def cmd_overview(args):
    """查看账户概览"""
    config = get_config(args.config)
    client = create_client(args.config)
    
    if not client.is_connected():
        print("❌ 连接 Google Ads API 失败，请检查配置")
        return 1
    
    overview = client.get_account_overview()
    
    if not overview:
        print("❌ 无法获取账户数据")
        return 1
    
    print("\n" + "="*50)
    print("📊 Google Ads 账户概览")
    print("="*50)
    print(f"账户 ID: {overview.customer_id}")
    print(f"账户名称: {overview.customer_descriptive_name}")
    print("-"*50)
    print(f"展示次数: {overview.impressions:,}")
    print(f"点击次数: {overview.clicks:,}")
    print(f"总花费: ${overview.cost:,.2f}")
    print(f"转化数: {overview.conversions:,}")
    print("-"*50)
    print(f"点击率 (CTR): {overview.ctr:.2f}%")
    print(f"平均 CPC: ${overview.cpc:.2f}")
    print(f"平均转化成本: ${overview.cost_per_conversion:.2f}")
    print("="*50 + "\n")
    
    return 0


def cmd_campaigns(args):
    """查看广告系列"""
    config = get_config(args.config)
    client = create_client(args.config)
    
    if not client.is_connected():
        print("❌ 连接失败")
        return 1
    
    campaigns = client.get_campaigns(args.status)
    
    if not campaigns:
        print("❌ 无广告系列数据")
        return 1
    
    print(f"\n📢 广告系列列表 ({len(campaigns)} 个)\n")
    print(f"{'名称':<40} {'状态':<8} {'花费':>12} {'CTR':>8} {'CPC':>8}")
    print("-"*80)
    
    for c in campaigns[:args.limit]:
        print(f"{c.campaign_name[:38]:<40} {c.status:<8} ${c.cost:>10.2f} {c.ctr:>7.2f}% ${c.cpc:>7.2f}")
    
    print()
    return 0


def cmd_analyze(args):
    """分析广告表现"""
    config = get_config(args.config)
    client = create_client(args.config)
    
    if not client.is_connected():
        print("❌ 连接失败")
        return 1
    
    analyzer = analyze_performance(client, config)
    
    if args.period == 'all':
        result = analyzer.analyze_overall_performance()
        print("\n📈 整体表现分析\n")
        print(f"展示次数: {result['overview']['impressions']:,}")
        print(f"点击次数: {result['overview']['clicks']:,}")
        print(f"总花费: ${result['overview']['cost']:,.2f}")
        print(f"CTR: {result['overview']['ctr']:.2f}%")
        print(f"CPC: ${result['overview']['cpc']:.2f}")
        print(f"\n趋势变化:")
        print(f"  CTR 变化: {result['trends']['ctr_change']:+.2f}%")
        print(f"  CPC 变化: {result['trends']['cpc_change']:+.2f}%")
    
    elif args.period == 'campaigns':
        result = analyzer.analyze_campaigns()
        print(f"\n📢 广告系列分析 (共 {result['total_campaigns']} 个)\n")
        print(f"总花费: ${result['total_cost']:,.2f}")
        print(f"总展示: {result['total_impressions']:,}")
        print(f"总点击: {result['total_clicks']:,}\n")
        print(f"{'名称':<35} {'状态':<8} {'花费':>10} {'CTR':>6} {'效率':>6}")
        print("-"*70)
        for c in result['campaigns'][:args.limit]:
            print(f"{c['name'][:33]:<35} {c['status']:<8} ${c['cost']:>8.2f} {c['ctr']:>5.1f}% {c['efficiency']:>5.0f}")
    
    print()
    return 0


def cmd_recommend(args):
    """获取优化建议"""
    config = get_config(args.config)
    client = create_client(args.config)
    
    if not client.is_connected():
        print("❌ 连接失败")
        return 1
    
    recommendations = get_recommendations(client, config)
    
    print("\n💡 优化建议\n")
    
    if not recommendations:
        print("🎉 没有发现需要优化的问题！")
        return 0
    
    priority_icons = {'high': '🔴', 'medium': '🟡', 'low': '🟢'}
    
    for i, rec in enumerate(recommendations, 1):
        print(f"{priority_icons.get(rec.priority, '⚪')} [{rec.priority.upper()}] {rec.title}")
        print(f"   {rec.message}")
        print(f"   📌 建议: {rec.action}")
        if rec.campaign_name:
            print(f"   📍 广告系列: {rec.campaign_name}")
        print()
        
        if args.limit and i >= args.limit:
            break
    
    return 0


def cmd_health(args):
    """检查账户健康状态"""
    config = get_config(args.config)
    client = create_client(args.config)
    
    if not client.is_connected():
        print("❌ 连接失败")
        return 1
    
    health = client.get_account_health()
    
    if health.get('status') == 'error':
        print(f"❌ 获取健康状态失败: {health.get('error')}")
        return 1
    
    print("\n🏥 账户健康检查\n")
    print(f"账户: {health['account_name']} ({health['account_id']})")
    print(f"状态: {'✅ 健康' if health['status'] == 'healthy' else '⚠️ 需要关注'}")
    print(f"广告系列: {health['active_campaigns']} 活跃 / {health['total_campaigns']} 总计")
    print(f"总花费: ${health['total_cost']:,.2f}")
    print(f"CTR: {health['overall_ctr']:.2f}%")
    print(f"CPC: ${health['overall_cpc']:.2f}")
    
    # 如果有异常，发送警报
    if args.alert:
        analyzer = analyze_performance(client, config)
        anomalies = analyzer.detect_anomalies()
        
        if anomalies:
            print(f"\n⚠️ 发现 {len(anomalies)} 个异常:")
            for a in anomalies:
                print(f"  - {a['message']} ({a['metric']}: {a['current']})")
    
    print()
    return 0


def cmd_report(args):
    """生成报告"""
    config = get_config(args.config)
    client = create_client(args.config)
    
    if not client.is_connected():
        print("❌ 连接失败")
        return 1
    
    analyzer = analyze_performance(client, config)
    report = analyzer.generate_report(args.type)
    
    # 输出到控制台
    print(f"\n📋 {args.type.capitalize()} 报告\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    
    # 保存到文件
    if args.output:
        output_file = Path(args.output)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"\n✅ 报告已保存到: {output_file}")
    
    return 0


def cmd_monitor(args):
    """启动监控"""
    config = get_config(args.config)
    client = create_client(args.config)
    
    if not client.is_connected():
        print("❌ 连接失败")
        return 1
    
    print(f"\n🔍 启动广告监控 (间隔: {args.interval} 分钟)\n")
    print("按 Ctrl+C 停止监控\n")
    
    def check_ads():
        analyzer = analyze_performance(client, config)
        overview = client.get_account_overview()
        
        return {
            'summary': {
                'impressions': overview.impressions,
                'clicks': overview.clicks,
                'cost': overview.cost,
                'ctr': overview.ctr,
                'cpc': overview.cpc
            },
            'anomalies': analyzer.detect_anomalies()
        }
    
    monitor = create_monitor(
        interval=args.interval,
        alert_channels=['console'],
        config=config
    )
    monitor.set_check_callback(check_ads)
    
    try:
        monitor.start()
    except KeyboardInterrupt:
        print("\n\n⏹️ 监控已停止")
    
    return 0


def cmd_export(args):
    """导出数据"""
    config = get_config(args.config)
    client = create_client(args.config)
    
    if not client.is_connected():
        print("❌ 连接失败")
        return 1
    
    data = {
        'exported_at': datetime.now().isoformat(),
        'campaigns': [],
        'keywords': [],
        'daily_stats': []
    }
    
    # 导出广告系列
    campaigns = client.get_campaigns()
    for c in campaigns:
        data['campaigns'].append({
            'id': c.campaign_id,
            'name': c.campaign_name,
            'status': c.status,
            'impressions': c.impressions,
            'clicks': c.clicks,
            'conversions': c.conversions,
            'cost': c.cost,
            'ctr': c.ctr,
            'cpc': c.cpc
        })
    
    # 导出关键词
    if args.keywords:
        keywords = client.get_keyword_performance(100)
        data['keywords'] = keywords
    
    # 导出每日统计
    if args.daily:
        data['daily_stats'] = client.get_daily_stats(30)
    
    # 保存文件
    output_file = Path(args.output)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        if args.format == 'csv':
            # 简单处理：导出为 JSON
            json.dump(data, f, indent=2, ensure_ascii=False)
        else:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ 数据已导出到: {output_file}")
    print(f"   广告系列: {len(data['campaigns'])}")
    print(f"   关键词: {len(data['keywords'])}")
    print(f"   每日统计: {len(data['daily_stats'])}")
    
    return 0


def main():
    parser = argparse.ArgumentParser(
        description='Google Ads 管理工具',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('--config', '-c', help='配置文件路径')
    parser.add_argument('--verbose', '-v', action='store_true', help='详细输出')
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # overview 命令
    cmd_overview_parser = subparsers.add_parser('overview', help='查看账户概览')
    cmd_overview_parser.set_defaults(func=cmd_overview)
    
    # campaigns 命令
    cmd_campaigns_parser = subparsers.add_parser('campaigns', help='查看广告系列')
    cmd_campaigns_parser.add_argument('--status', '-s', choices=['enabled', 'paused', 'removed'], 
                                     help='状态过滤')
    cmd_campaigns_parser.add_argument('--limit', '-l', type=int, default=20, help='显示数量')
    cmd_campaigns_parser.set_defaults(func=cmd_campaigns)
    
    # analyze 命令
    cmd_analyze_parser = subparsers.add_parser('analyze', help='分析广告表现')
    cmd_analyze_parser.add_argument('--period', '-p', choices=['all', 'campaigns'], 
                                   default='all', help='分析范围')
    cmd_analyze_parser.add_argument('--limit', '-l', type=int, default=10, help='显示数量')
    cmd_analyze_parser.set_defaults(func=cmd_analyze)
    
    # recommend 命令
    cmd_recommend_parser = subparsers.add_parser('recommend', help='获取优化建议')
    cmd_recommend_parser.add_argument('--limit', '-l', type=int, default=10, help='建议数量')
    cmd_recommend_parser.set_defaults(func=cmd_recommend)
    
    # health 命令
    cmd_health_parser = subparsers.add_parser('health', help='检查账户健康')
    cmd_health_parser.add_argument('--alert', '-a', action='store_true', 
                                  help='发现异常时发送警报')
    cmd_health_parser.set_defaults(func=cmd_health)
    
    # report 命令
    cmd_report_parser = subparsers.add_parser('report', help='生成报告')
    cmd_report_parser.add_argument('--type', '-t', choices=['daily', 'weekly', 'monthly'],
                                  default='daily', help='报告类型')
    cmd_report_parser.add_argument('--output', '-o', help='输出文件路径')
    cmd_report_parser.set_defaults(func=cmd_report)
    
    # monitor 命令
    cmd_monitor_parser = subparsers.add_parser('monitor', help='启动监控')
    cmd_monitor_parser.add_argument('--interval', '-i', type=int, default=60, 
                                    help='检查间隔（分钟）')
    cmd_monitor_parser.set_defaults(func=cmd_monitor)
    
    # export 命令
    cmd_export_parser = subparsers.add_parser('export', help='导出数据')
    cmd_export_parser.add_argument('--output', '-o', default='google-ads-export.json',
                                  help='输出文件路径')
    cmd_export_parser.add_argument('--format', '-f', choices=['json', 'csv'], default='json')
    cmd_export_parser.add_argument('--keywords', '-k', action='store_true', help='包含关键词')
    cmd_export_parser.add_argument('--daily', '-d', action='store_true', help='包含每日统计')
    cmd_export_parser.set_defaults(func=cmd_export)
    
    args = parser.parse_args()
    
    # 设置日志级别
    setup_logging('DEBUG' if args.verbose else 'INFO')
    
    # 执行命令
    if hasattr(args, 'func'):
        try:
            return args.func(args)
        except Exception as e:
            logging.error(f"执行失败: {e}")
            if args.verbose:
                import traceback
                traceback.print_exc()
            return 1
    else:
        parser.print_help()
        return 0


if __name__ == '__main__':
    sys.exit(main())