#!/usr/bin/env python3
"""
Ahrefs API v3 Competitive Analysis for Chessnut
"""
import os
import requests
import json
from datetime import datetime

AHREFS_TOKEN = "yPa4qH_xz3adTDXi68GJnGJ1v-C8B0nvDP7nK_1Y"
COMPETITORS = ["chessnutech.com", "playchessup.com", "gochess.life", "squareoffnow.com"]

def get_ahrefs_data(target):
    """Fetch domain overview from Ahrefs API v3"""
    headers = {
        "Authorization": f"Bearer {AHREFS_TOKEN}",
        "Accept": "application/json"
    }
    
    # Using v3 site-explorer overview endpoint
    url = f"https://api.ahrefs.com/v3/site-explorer/overview?target={target}"
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        print(f"[{target}] Status: {response.status_code}")
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"[{target}] Response: {response.text[:200]}")
            return None
    except Exception as e:
        print(f"[{target}] Error: {e}")
        return None

def get_domain_rating(target):
    """Fetch Domain Rating specifically"""
    headers = {
        "Authorization": f"Bearer {AHREFS_TOKEN}",
        "Accept": "application/json"
    }
    
    url = f"https://api.ahrefs.com/v3/site-explorer/domain-rating?target={target}"
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        return None

def get_organic_keywords(target):
    """Get top organic keywords"""
    headers = {
        "Authorization": f"Bearer {AHREFS_TOKEN}",
        "Accept": "application/json"
    }
    
    url = f"https://api.ahrefs.com/v3/site-explorer/organic-keywords?target={target}&limit=10"
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        return None

def get_backlinks_summary(target):
    """Get backlinks overview"""
    headers = {
        "Authorization": f"Bearer {AHREFS_TOKEN}",
        "Accept": "application/json"
    }
    
    url = f"https://api.ahrefs.com/v3/site-explorer/backlinks?target={target}&limit=5"
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        return None

if __name__ == "__main__":
    print("=" * 80)
    print("AHREFS COMPETITIVE ANALYSIS - CHESSNUT VS RIVALS")
    print("=" * 80)
    
    results = {}
    
    for domain in COMPETITORS:
        print(f"\n{'='*40}")
        print(f"Analyzing: {domain}")
        print(f"{'='*40}")
        
        domain_data = {}
        
        # Get Domain Rating
        dr_data = get_domain_rating(domain)
        if dr_data and 'domain_rating' in dr_data:
            domain_data['DR'] = dr_data['domain_rating']
            print(f"  Domain Rating: {dr_data['domain_rating']}")
        
        # Get Overview
        overview = get_ahrefs_data(domain)
        if overview and 'metrics' in overview:
            metrics = overview['metrics']
            domain_data['RefDomains'] = metrics.get('referring_domains', 'N/A')
            domain_data['Backlinks'] = metrics.get('backlinks', 'N/A')
            domain_data['OrganicTraffic'] = metrics.get('org_traffic', 'N/A')
            domain_data['OrganicKeywords'] = metrics.get('org_keywords', 'N/A')
            
            print(f"  Ref Domains: {domain_data.get('RefDomains', 'N/A')}")
            print(f"  Backlinks: {domain_data.get('Backlinks', 'N/A')}")
            print(f"  Organic Traffic: {domain_data.get('OrganicTraffic', 'N/A')}")
            print(f"  Organic Keywords: {domain_data.get('OrganicKeywords', 'N/A')}")
        
        # Get Top Keywords
        keywords = get_organic_keywords(domain)
        if keywords and 'keywords' in keywords:
            top_kw = [k.get('keyword', '') for k in keywords.get('keywords', [])[:5]]
            domain_data['TopKeywords'] = top_kw
            print(f"  Top Keywords: {', '.join(top_kw[:3])}")
        
        results[domain] = domain_data
    
    # Summary Table
    print("\n" + "=" * 80)
    print("SUMMARY COMPARISON TABLE")
    print("=" * 80)
    print(f"{'Domain':<22} | {'DR':<6} | {'RefDomains':<12} | {'Backlinks':<10} | {'Traffic':<10} | {'Keywords'}")
    print("-" * 90)
    
    for domain, data in results.items():
        dr = data.get('DR', 'N/A')
        ref = data.get('RefDomains', 'N/A')
        bl = data.get('Backlinks', 'N/A')
        traffic = data.get('OrganicTraffic', 'N/A')
        kw = data.get('OrganicKeywords', 'N/A')
        print(f"{domain:<22} | {str(dr):<6} | {str(ref):<12} | {str(bl):<10} | {str(traffic):<10} | {str(kw)}")
    
    print("=" * 80)