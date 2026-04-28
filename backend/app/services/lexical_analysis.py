import re
import math
from urllib.parse import urlparse
import tldextract

class URLExtractor:
    @staticmethod
    def calculate_entropy(text: str) -> float:
        """Calculates the Shannon entropy of a string."""
        if not text:
            return 0.0
        probabilities = [float(text.count(c)) / len(text) for c in set(text)]
        return -sum(p * math.log2(p) for p in probabilities)

    @staticmethod
    def extract_features(url: str) -> dict:
        """
        Extracts comprehensive lexical features from a given URL string.
        All URLs are protocol-normalized to avoid the dataset bias where
        benign URLs lack protocols and malicious ones include them.
        
        Returns features matching the model's FEATURE_ORDER for inference.
        """
        features = {}
        
        # Normalize: Strip existing protocols and use a dummy 'http://' 
        # to ensure consistent hostname/path parsing.
        clean_url = url.replace('http://', '').replace('https://', '').strip('/')
        norm_url = 'http://' + clean_url
        
        # Parse the URL with error handling for malformed URLs
        try:
            parsed_url = urlparse(norm_url)
            hostname = parsed_url.hostname or ""
            path = parsed_url.path or ""
            port = parsed_url.port
        except ValueError:
            hostname = ""
            path = ""
            port = None
            
        # Robust extraction using tldextract
        ext = tldextract.extract(url)
        domain = ext.domain
        subdomain = ext.subdomain
        suffix = ext.suffix.lower()
        
        # Count special characters - these map directly to CSV column names
        features['url_len'] = len(clean_url)
        features['@'] = clean_url.count('@')
        features['?'] = clean_url.count('?')
        features['-'] = clean_url.count('-')
        features['='] = clean_url.count('=')
        features['.'] = clean_url.count('.')
        features['#'] = clean_url.count('#')
        features['%'] = clean_url.count('%')
        features['+'] = clean_url.count('+')
        features['$'] = clean_url.count('$')
        features['!'] = clean_url.count('!')
        features['*'] = clean_url.count('*')
        features[','] = clean_url.count(',')
        features['//'] = clean_url.count('//')
        
        # Digits and letters
        features['digits'] = sum(c.isdigit() for c in clean_url)
        features['letters'] = sum(c.isalpha() for c in clean_url)
        
        # Domain/URL structure features (matching CSV column names)
        features['abnormal_url'] = 1 if hostname and hostname in path else 0
        features['https'] = 1 if url.startswith('https://') else 0
        features['Shortining_Service'] = 0  # Would need external lookup - default to 0
        features['having_ip_address'] = 1 if re.match(r'^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$', hostname) else 0
        
        # Phishing indicators - urgency words
        urgency_words = ['urgent', 'immediately', 'act now', 'limited time', 'expires', 'today', '24 hours']
        features['phish_urgency_words'] = sum(1 for word in urgency_words if word in clean_url.lower())
        
        # Security words
        security_words = ['secure', 'verify', 'confirm', 'account', 'update', 'password', 'credential']
        features['phish_security_words'] = sum(1 for word in security_words if word in clean_url.lower())
        
        # Brand mentions in URL
        brands = ['google', 'facebook', 'microsoft', 'apple', 'amazon', 'netflix', 'paypal', 'facebook', 'instagram', 'twitter']
        features['phish_brand_mentions'] = sum(1 for brand in brands if brand in clean_url.lower())
        
        # Brand hijacking (brand in subdomain but not in main domain)
        features['phish_brand_hijack'] = 1 if any(brand in subdomain.lower() and brand not in domain.lower() for brand in brands) else 0
        
        # Subdomain depth
        subdomain_count = len(subdomain.split('.')) if subdomain else 0
        features['phish_multiple_subdomains'] = 1 if subdomain_count > 1 else 0
        
        # Path features
        features['phish_long_path'] = 1 if len(path) > 50 else 0
        
        # Params count
        features['phish_many_params'] = 1 if path.count('&') > 2 else 0
        
        # Suspicious TLD
        suspicious_tlds = {'xyz', 'top', 'ga', 'tk', 'ml', 'cf', 'gq', 'icu', 'monster', 'zip', 'bid', 'stream', 'click', 'link', 'work', 'buzz'}
        features['phish_suspicious_tld'] = 1 if suffix in suspicious_tlds else 0
        
        # Advanced phishing indicators
        features['phish_adv_exact_brand_match'] = features['phish_brand_mentions']
        features['phish_adv_brand_in_subdomain'] = features['phish_brand_hijack']
        features['phish_adv_brand_in_path'] = 1 if any(brand in path.lower() for brand in brands) else 0
        
        # Hyphen count in domain
        features['phish_adv_hyphen_count'] = domain.count('-') if domain else 0
        
        # Number count in domain  
        features['phish_adv_number_count'] = sum(c.isdigit() for c in domain) if domain else 0
        
        features['phish_adv_suspicious_tld'] = features['phish_suspicious_tld']
        
        # Long domain
        features['phish_adv_long_domain'] = 1 if len(domain) > 25 else 0
        
        # Many subdomains
        features['phish_adv_many_subdomains'] = features['phish_multiple_subdomains']
        
        # Encoded chars
        features['phish_adv_encoded_chars'] = 1 if '%' in url and len(url) > 20 else 0
        
        # Path keywords
        path_keywords = ['login', 'signin', 'verify', 'account', 'secure', 'auth', 'confirm', 'password', 'banking']
        features['phish_adv_path_keywords'] = 1 if any(p in path.lower() for p in path_keywords) else 0
        
        # Has redirect
        features['phish_adv_has_redirect'] = 1 if '//' in path else 0
        
        features['phish_adv_many_params'] = features['phish_many_params']
        
        # Path has hacked terms
        hacked_terms = ['hack', 'deface', 'compromised', 'exploit', 'vuln']
        features['path_has_hacked_terms'] = sum(1 for term in hacked_terms if term in clean_url.lower())
        
        # Suspicious extension
        suspicious_exts = ['.php', '.html', '.htm', '.exe', '.scr', '.bat', '.sh']
        features['suspicious_extension'] = 1 if any(clean_url.lower().endswith(ext) for ext in suspicious_exts) else 0
        
        # Path underscore count
        features['path_underscore_count'] = path.count('_') if path else 0
        
        # Is gov/edu
        features['is_gov_edu'] = 1 if suffix in ('gov', 'edu', 'ac.uk') else 0
        
        return features