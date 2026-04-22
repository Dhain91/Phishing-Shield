

TRUSTED_DOMAINS = {
    # Tech Giants
    "google.com", "google.co.uk", "youtube.com", "microsoft.com", "apple.com", 
    "amazon.com", "github.com", "stackoverflow.com", "cloudflare.com",
    
    # Social Media
    "facebook.com", "instagram.com", "twitter.com", "linkedin.com", "reddit.com", 
    "t.co", "messenger.com", "whatsapp.com", "discord.com",
    
    # Tools & Services
    "netflix.com", "spotify.com", "zoom.us", "dropbox.com", "slack.com", 
    "openai.com", "adobe.com", "canva.com", "wordpress.com",
    
    # Search & Info
    "wikipedia.org", "bing.com", "duckduckgo.com", "yahoo.com", "baidu.com",
    
    # Government/Education (General TLDs often trusted)
    "gov.uk", "gov.au", "edu.au", "ca.gov"
}

def is_whitelisted(url: str) -> bool:
    """
    Checks if a URL belongs to a high-authority trusted domain.
    """
    from urllib.parse import urlparse
    
    # Ensure scheme exists for parsing
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
        
    try:
        domain = urlparse(url).netloc.lower()
        # Remove 'www.' for a cleaner match
        if domain.startswith('www.'):
            domain = domain[4:]
            
        # Check for direct match or if it ends with a trusted domain (for subdomains)
        for trusted in TRUSTED_DOMAINS:
            if domain == trusted or domain.endswith("." + trusted):
                return True
        return False
    except:
        return False