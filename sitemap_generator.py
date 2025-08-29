# Sitemap.xml Generation Sample for Flask App
# Add this to your main Flask application file (e.g., app.py)

from flask import Flask, Response, url_for, request
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET

app = Flask(__name__)

@app.route('/sitemap.xml')
def sitemap():
    """
    Generate dynamic sitemap.xml for SEO optimization
    """
    # Create the root element with namespace
    urlset = ET.Element('urlset', xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    
    # Base URL for your site
    base_url = request.url_root.rstrip('/')
    
    # Static pages
    static_pages = [
        {'loc': '/', 'changefreq': 'daily', 'priority': '1.0'},
        {'loc': '/about', 'changefreq': 'monthly', 'priority': '0.8'},
        {'loc': '/contact', 'changefreq': 'monthly', 'priority': '0.8'},
        {'loc': '/privacy', 'changefreq': 'monthly', 'priority': '0.5'},
        {'loc': '/terms', 'changefreq': 'monthly', 'priority': '0.5'},
    ]
    
    # Category pages
    categories = ['electronics', 'fashion', 'home', 'appliances', 'gadgets', 'beauty', 'sports', 'toys']
    category_pages = [
        {'loc': f'/{category}', 'changefreq': 'daily', 'priority': '0.9'}
        for category in categories
    ]
    
    # Combine all pages
    all_pages = static_pages + category_pages
    
    # Add each page to sitemap
    for page in all_pages:
        url_element = ET.SubElement(urlset, 'url')
        
        # Location (required)
        loc = ET.SubElement(url_element, 'loc')
        loc.text = base_url + page['loc']
        
        # Last modification (optional but recommended)
        lastmod = ET.SubElement(url_element, 'lastmod')
        lastmod.text = datetime.now().strftime('%Y-%m-%d')
        
        # Change frequency (optional)
        changefreq = ET.SubElement(url_element, 'changefreq')
        changefreq.text = page['changefreq']
        
        # Priority (optional)
        priority = ET.SubElement(url_element, 'priority')
        priority.text = page['priority']
    
    # Generate XML string
    rough_string = ET.tostring(urlset, encoding='utf-8')
    
    # Pretty print the XML
    from xml.dom import minidom
    parsed = minidom.parseString(rough_string)
    pretty_xml = parsed.toprettyxml(indent="  ", encoding='utf-8')
    
    # Remove first line (XML declaration is added automatically by Flask)
    pretty_xml = b'\n'.join(pretty_xml.split(b'\n')[1:])
    
    return Response(pretty_xml, mimetype='application/xml')

@app.route('/robots.txt')
def robots():
    """
    Generate robots.txt file for search engines
    """
    base_url = request.url_root.rstrip('/')
    
    robots_content = f"""User-agent: *
Allow: /
Disallow: /admin/
Disallow: /api/private/
Disallow: /temp/
Crawl-delay: 1

# Sitemap location
Sitemap: {base_url}/sitemap.xml

# Additional directives for specific bots
User-agent: Googlebot
Allow: /
Crawl-delay: 0

User-agent: Bingbot
Allow: /
Crawl-delay: 1

User-agent: facebookexternalhit
Allow: /

User-agent: Twitterbot
Allow: /
"""
    
    return Response(robots_content, mimetype='text/plain')

if __name__ == '__main__':
    # Test the sitemap generation
    with app.test_request_context():
        print("Testing sitemap generation...")
        response = sitemap()
        print(f"Sitemap generated successfully: {len(response.data)} bytes")
        
        print("Testing robots.txt generation...")
        robots_response = robots()
        print(f"Robots.txt generated successfully: {len(robots_response.data)} bytes")
        print("\nRobots.txt content:")
        print(robots_response.data.decode())

# Usage Instructions:
# 1. Add the sitemap() and robots() functions to your main Flask app
# 2. Test locally by visiting: http://localhost:5000/sitemap.xml
# 3. Test robots.txt by visiting: http://localhost:5000/robots.txt
# 4. Submit your sitemap to Google Search Console and Bing Webmaster Tools
# 5. Verify robots.txt is accessible to search engines

# Advanced features you can add:
# - Dynamic product URLs from your database
# - Language-specific sitemaps for international SEO
# - Image sitemaps for product images
# - News sitemaps if you have a blog/news section
# - Video sitemaps for product videos
# - Mobile-specific URLs if you have a separate mobile site

# Example of dynamic product URLs (uncomment and modify as needed):
"""
def get_product_urls():
    # Replace with your actual database query
    # products = db.session.query(Product).all()
    product_urls = []
    
    # Mock data - replace with real data
    sample_products = [
        {'id': 1, 'slug': 'smartphone-deal', 'updated': datetime.now()},
        {'id': 2, 'slug': 'laptop-offer', 'updated': datetime.now()},
    ]
    
    for product in sample_products:
        product_urls.append({
            'loc': f'/deal/{product["slug"]}',
            'lastmod': product['updated'].strftime('%Y-%m-%d'),
            'changefreq': 'weekly',
            'priority': '0.7'
        })
    
    return product_urls
"""
