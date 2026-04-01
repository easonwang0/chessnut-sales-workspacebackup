import urllib.request
import urllib.parse
import json
import re
from datetime import datetime

def search_youtube(query, max_results=10):
    url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}&sp=CAI%253D" # CAI%3D sorts by upload date
    
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    
    try:
        html = urllib.request.urlopen(req).read().decode('utf-8')
        
        # Extract initial data JSON
        match = re.search(r'ytInitialData = (\{.+?\});</script>', html)
        if not match:
            return []
            
        data = json.loads(match.group(1))
        
        # Navigate the complex JSON structure (fragile but works without API key)
        contents = data.get('contents', {}).get('twoColumnSearchResultsRenderer', {}).get('primaryContents', {}).get('sectionListRenderer', {}).get('contents', [])
        
        videos = []
        for content in contents:
            items = content.get('itemSectionRenderer', {}).get('contents', [])
            for item in items:
                video_data = item.get('videoRenderer')
                if not video_data:
                    continue
                    
                title_runs = video_data.get('title', {}).get('runs', [])
                title = "".join([run.get('text', '') for run in title_runs])
                
                video_id = video_data.get('videoId')
                
                view_count_text = video_data.get('viewCountText', {}).get('simpleText', '0 views')
                views_match = re.search(r'([\d,]+K?M?)', view_count_text)
                views = views_match.group(1) if views_match else '0'
                
                published_time = video_data.get('publishedTimeText', {}).get('simpleText', 'Unknown')
                
                channel_name = video_data.get('ownerText', {}).get('runs', [{}])[0].get('text', 'Unknown')
                
                videos.append({
                    'title': title,
                    'url': f"https://www.youtube.com/watch?v={video_id}",
                    'views': views,
                    'published': published_time,
                    'channel': channel_name,
                    'brand': query
                })
                
                if len(videos) >= max_results:
                    return videos
                    
        return videos
    except Exception as e:
        print(f"Error searching {query}: {e}")
        return []

if __name__ == "__main__":
    brands = ["Chessnut", "ChessUp", "GoChess"]
    all_videos = []
    
    for brand in brands:
        print(f"Searching for {brand}...")
        results = search_youtube(brand, max_results=15)
        all_videos.extend(results)
        
    print(json.dumps(all_videos, indent=2))
