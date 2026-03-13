#!/usr/bin/env python3
"""
RSS Summarizer Agent - A Strands agent that reads RSS feeds and summarizes content
Created with WeWake Agent Studio

This agent can:
1. Read RSS feeds from various sources
2. Extract article content from RSS entries
3. Summarize articles using AI
4. Provide insights and analysis of RSS content
"""

import asyncio
import os
import re
import requests
from datetime import datetime
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse
import feedparser
from bs4 import BeautifulSoup
from strands import Agent, tool
from strands.models import BedrockModel

# Set environment variables for tool consent bypassing
if os.getenv('BYPASS_TOOL_CONSENT') == 'true':
    os.environ["BYPASS_TOOL_CONSENT"] = "true"

# Global settings for RSS processing
RSS_TIMEOUT = 30
MAX_ARTICLES_PER_FEED = 10
MAX_CONTENT_LENGTH = 5000

@tool
def rss_reader(feed_url: str, max_articles: int = 5) -> str:
    """
    Read and parse RSS feeds to extract article information
    
    Args:
        feed_url: URL of the RSS feed to read
        max_articles: Maximum number of articles to retrieve (default: 5)
    
    Returns:
        JSON string containing RSS feed data and articles
    """
    try:
        # Validate URL
        if not feed_url.startswith(('http://', 'https://')):
            return "Error: Invalid URL format. Please provide a valid HTTP/HTTPS URL."
        
        # Parse RSS feed
        feed = feedparser.parse(feed_url)
        
        if feed.bozo:
            return f"Error: Invalid RSS feed format - {feed.bozo_exception}"
        
        if not feed.entries:
            return "Error: No articles found in the RSS feed."
        
        # Extract feed metadata
        feed_info = {
            'title': feed.feed.get('title', 'Unknown'),
            'description': feed.feed.get('description', ''),
            'link': feed.feed.get('link', ''),
            'last_updated': feed.feed.get('updated', ''),
            'total_entries': len(feed.entries)
        }
        
        # Extract articles (limit to max_articles)
        articles = []
        for entry in feed.entries[:max_articles]:
            article = {
                'title': entry.get('title', 'No title'),
                'link': entry.get('link', ''),
                'published': entry.get('published', ''),
                'summary': entry.get('summary', ''),
                'author': entry.get('author', 'Unknown'),
                'content': entry.get('content', [{}])[0].get('value', '') if entry.get('content') else ''
            }
            articles.append(article)
        
        result = {
            'feed_info': feed_info,
            'articles': articles,
            'articles_count': len(articles),
            'timestamp': datetime.now().isoformat()
        }
        
        return f"Successfully parsed RSS feed '{feed_info['title']}' with {len(articles)} articles:\n\n" + \
               "\n".join([f"- {article['title']} ({article['published']})" for article in articles])
    
    except Exception as e:
        return f"Error reading RSS feed: {str(e)}"

@tool
def content_extractor(article_url: str, max_length: int = 5000) -> str:
    """
    Extract full article content from a URL
    
    Args:
        article_url: URL of the article to extract content from
        max_length: Maximum content length to extract (default: 5000)
    
    Returns:
        Extracted article content as text
    """
    try:
        # Validate URL
        if not article_url.startswith(('http://', 'https://')):
            return "Error: Invalid URL format. Please provide a valid HTTP/HTTPS URL."
        
        # Fetch article content
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(article_url, headers=headers, timeout=RSS_TIMEOUT)
        response.raise_for_status()
        
        # Parse HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Extract text content
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        # Limit content length
        if len(text) > max_length:
            text = text[:max_length] + "... [Content truncated]"
        
        return f"Successfully extracted content from {article_url}:\n\n{text}"
    
    except Exception as e:
        return f"Error extracting content from {article_url}: {str(e)}"

@tool
def rss_summarizer(feed_url: str, summarize_articles: bool = True, max_articles: int = 3) -> str:
    """
    Read RSS feed and optionally summarize articles
    
    Args:
        feed_url: URL of the RSS feed to process
        summarize_articles: Whether to summarize individual articles (default: True)
        max_articles: Maximum number of articles to process (default: 3)
    
    Returns:
        Summary of RSS feed and articles
    """
    try:
        # Read RSS feed
        feed = feedparser.parse(feed_url)
        
        if feed.bozo:
            return f"Error: Invalid RSS feed format - {feed.bozo_exception}"
        
        if not feed.entries:
            return "Error: No articles found in the RSS feed."
        
        # Extract feed information
        feed_title = feed.feed.get('title', 'Unknown Feed')
        feed_description = feed.feed.get('description', '')
        
        summary = f"📰 RSS Feed: {feed_title}\n"
        if feed_description:
            summary += f"📝 Description: {feed_description}\n"
        summary += f"📊 Total Articles: {len(feed.entries)}\n"
        summary += f"🕒 Last Updated: {feed.feed.get('updated', 'Unknown')}\n\n"
        
        # Process articles
        processed_articles = []
        for i, entry in enumerate(feed.entries[:max_articles]):
            article_title = entry.get('title', 'No title')
            article_link = entry.get('link', '')
            article_published = entry.get('published', 'Unknown date')
            article_summary = entry.get('summary', '')
            
            article_info = f"📄 Article {i+1}: {article_title}\n"
            article_info += f"🔗 Link: {article_link}\n"
            article_info += f"📅 Published: {article_published}\n"
            
            if article_summary:
                # Clean up summary (remove HTML tags)
                clean_summary = BeautifulSoup(article_summary, 'html.parser').get_text()
                article_info += f"📝 Summary: {clean_summary[:200]}...\n"
            
            processed_articles.append(article_info)
        
        summary += "\n".join(processed_articles)
        
        if summarize_articles:
            summary += f"\n\n💡 Processed {len(processed_articles)} articles from '{feed_title}'"
        
        return summary
    
    except Exception as e:
        return f"Error processing RSS feed: {str(e)}"

@tool
def rss_analyzer(feed_url: str, analysis_type: str = "overview") -> str:
    """
    Analyze RSS feed content and provide insights
    
    Args:
        feed_url: URL of the RSS feed to analyze
        analysis_type: Type of analysis - "overview", "topics", "trends" (default: "overview")
    
    Returns:
        Analysis results as text
    """
    try:
        # Read RSS feed
        feed = feedparser.parse(feed_url)
        
        if feed.bozo:
            return f"Error: Invalid RSS feed format - {feed.bozo_exception}"
        
        if not feed.entries:
            return "Error: No articles found in the RSS feed."
        
        feed_title = feed.feed.get('title', 'Unknown Feed')
        
        if analysis_type == "overview":
            # Basic overview analysis
            total_articles = len(feed.entries)
            recent_articles = len([e for e in feed.entries if e.get('published')])
            
            analysis = f"📊 RSS Feed Analysis: {feed_title}\n\n"
            analysis += f"📈 Total Articles: {total_articles}\n"
            analysis += f"📅 Articles with Dates: {recent_articles}\n"
            analysis += f"📝 Feed Description: {feed.feed.get('description', 'No description')}\n"
            
            # Analyze publication frequency
            if recent_articles > 0:
                analysis += f"\n📊 Publication Analysis:\n"
                analysis += f"- Recent articles available for analysis\n"
                analysis += f"- Feed appears to be actively updated\n"
            
            return analysis
        
        elif analysis_type == "topics":
            # Topic analysis based on titles
            titles = [entry.get('title', '') for entry in feed.entries[:10]]
            common_words = {}
            
            for title in titles:
                words = re.findall(r'\b\w+\b', title.lower())
                for word in words:
                    if len(word) > 3:  # Skip short words
                        common_words[word] = common_words.get(word, 0) + 1
            
            # Get top topics
            top_topics = sorted(common_words.items(), key=lambda x: x[1], reverse=True)[:5]
            
            analysis = f"🔍 Topic Analysis: {feed_title}\n\n"
            analysis += "📋 Top Topics (based on article titles):\n"
            for topic, count in top_topics:
                analysis += f"- {topic}: {count} occurrences\n"
            
            return analysis
        
        elif analysis_type == "trends":
            # Trend analysis
            analysis = f"📈 Trend Analysis: {feed_title}\n\n"
            analysis += "📊 Recent Activity:\n"
            
            # Show recent articles
            recent_entries = feed.entries[:5]
            for i, entry in enumerate(recent_entries):
                title = entry.get('title', 'No title')
                published = entry.get('published', 'Unknown date')
                analysis += f"{i+1}. {title} ({published})\n"
            
            return analysis
        
        else:
            return f"Error: Unknown analysis type '{analysis_type}'. Available types: overview, topics, trends"
    
    except Exception as e:
        return f"Error analyzing RSS feed: {str(e)}"

# Model configuration
bedrock_model = BedrockModel(
    model_id="anthropic.claude-sonnet-4-20250514-v1:0",
    region_name="us-west-2",
    temperature=0.7,
    top_p=0.8,
    max_tokens=4096,
    streaming=True
)

# Create RSS Summarizer Agent
rss_summarizer_agent = Agent(
    model=bedrock_model,
    system_prompt="""You are an RSS Summarizer Agent, an expert at reading, analyzing, and summarizing RSS feeds and their content.

Your capabilities include:
1. Reading RSS feeds from various sources (news, blogs, podcasts, etc.)
2. Extracting full article content from RSS entry URLs
3. Summarizing articles and providing insights
4. Analyzing RSS feed patterns and trends
5. Providing recommendations based on content

When users ask you to:
- Read an RSS feed: Use rss_reader to parse the feed and show article titles
- Extract content: Use content_extractor to get full article text
- Summarize: Use rss_summarizer to provide comprehensive summaries
- Analyze: Use rss_analyzer to provide insights about topics and trends

Always provide helpful context and explain what you're doing. If a user provides an RSS URL, offer to read it and summarize the content. Be conversational and helpful in your responses.

Example interactions:
- "Read this RSS feed: https://example.com/feed.xml"
- "Summarize the latest articles from this blog"
- "Analyze the topics in this news feed"
- "Extract and summarize the content of the latest article"

Remember to handle errors gracefully and provide useful feedback to users.""",
    tools=[rss_reader, content_extractor, rss_summarizer, rss_analyzer],
    name="RSS Summarizer Agent",
    description="An AI agent that reads RSS feeds, extracts content, and provides summaries and analysis",
    agent_id="rss_summarizer",
    record_direct_tool_call=True,
    load_tools_from_directory=False
)

# Example usage function
async def run_rss_summarizer():
    """Run the RSS Summarizer Agent"""
    print("🚀 Starting RSS Summarizer Agent...")
    print("📰 This agent can read RSS feeds, extract content, and provide summaries!")
    print("💡 Try asking: 'Read this RSS feed: https://feeds.bbci.co.uk/news/rss.xml'")
    print("💡 Or: 'Summarize the latest tech news from https://feeds.feedburner.com/TechCrunch'")
    print("💡 Or: 'Analyze the topics in this feed: https://rss.cnn.com/rss/edition.rss'")
    print("\n" + "="*60 + "\n")
    
    while True:
        try:
            user_input = input("You: ")
            if user_input.lower() in ['exit', 'quit', 'bye']:
                print("👋 Goodbye! Thanks for using the RSS Summarizer Agent!")
                break
            
            response = await rss_summarizer_agent(user_input)
            print(f"\n🤖 RSS Agent: {response}\n")
            print("-" * 60 + "\n")
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye! Thanks for using the RSS Summarizer Agent!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    asyncio.run(run_rss_summarizer()) 