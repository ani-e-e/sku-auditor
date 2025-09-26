from flask import Flask, render_template, request, jsonify, send_file
import csv
import re
import os
import json
import logging
from datetime import datetime
import tempfile
import zipfile
from werkzeug.utils import secure_filename
import pandas as pd
import requests
from urllib.parse import quote_plus
import time

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SKUAuditor:
    def __init__(self):
        """Initialize the SKU Auditor with category data and configuration"""
        self.categories = self.load_categories()
        self.acronym_mapping = {
            'PAS': 'Power Assisted Steering',
            'ABS': 'Anti-lock Braking System',
            'ESP': 'Electronic Stability Program',
            'ASR': 'Acceleration Slip Regulation',
            'ECU': 'Electronic Control Unit',
            'EGR': 'Exhaust Gas Recirculation',
            'MAF': 'Mass Air Flow',
            'DPF': 'Diesel Particulate Filter',
            'SCR': 'Selective Catalytic Reduction',
            'CAT': 'Catalytic Converter',
            'O2': 'Oxygen Sensor',
            'IAC': 'Idle Air Control',
            'TPS': 'Throttle Position Sensor',
            'MAP': 'Manifold Absolute Pressure',
            'CMP': 'Camshaft Position Sensor',
            'CKP': 'Crankshaft Position Sensor',
            'VSS': 'Vehicle Speed Sensor',
            'HVAC': 'Heating Ventilation Air Conditioning'
        }
        
    def load_categories(self):
        """Load category lookup table from CSV file"""
        categories = {}
        try:
            with open('categories_lookup.csv', 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    categories[row['j_category']] = {
                        'main': row['j_category_main'],
                        'sub': row['j_category_sub']
                    }
        except FileNotFoundError:
            logger.warning("Categories lookup file not found. Creating default categories.")
            categories = self.create_default_categories()
        except Exception as e:
            logger.error(f"Error loading categories: {e}")
            categories = self.create_default_categories()
            
        return categories
    
    def create_default_categories(self):
        """Create default automotive categories if CSV not available"""
        return {
            'brake': {'main': 'Brakes & Hydraulics', 'sub': 'Brake Caliper'},
            'engine': {'main': 'Engine', 'sub': 'Fuel System'},
            'suspension': {'main': 'Suspension & Steering', 'sub': 'Suspension Components'},
            'electrical': {'main': 'Electrical', 'sub': 'Sensors'},
            'cooling': {'main': 'Engine', 'sub': 'Cooling System'},
            'transmission': {'main': 'Transmission', 'sub': 'Transmission Components'},
            'exhaust': {'main': 'Exhaust', 'sub': 'Exhaust System'},
            'body': {'main': 'Body & Trim', 'sub': 'Exterior'},
            'interior': {'main': 'Body & Trim', 'sub': 'Interior'}
        }
    
    def web_search(self, query):
        """Perform web search with fallback to Bentley-specific search"""
        try:
            # Primary search
            results = self._perform_search(query)
            
            # If no results, try with Bentley
            if not results or len(results) < 2:
                bentley_query = f"{query} bentley"
                bentley_results = self._perform_search(bentley_query)
                results.extend(bentley_results)
            
            return results[:5]  # Return top 5 results
            
        except Exception as e:
            logger.error(f"Web search error: {e}")
            return []
    
    def _perform_search(self, query):
        """Simulate web search - in production, integrate with search API"""
        # This is a placeholder for web search functionality
        # In production, integrate with Google Custom Search API or similar
        
        # For now, return simulated results based on common patterns
        simulated_results = []
        
        if 'CD4148' in query.upper():
            simulated_results = [
                {
                    'title': 'Rear Caliper Small Piston Dust Seal - CD4148',
                    'snippet': 'Also referred to as a rubber boot seal and used for the rear brake caliper to prevent contamination of the piston mechanism.',
                    'url': 'automotive-parts-site.com'
                },
                {
                    'title': 'Brake Caliper Dust Boot Seal',
                    'snippet': 'Rubber boot seal for brake caliper piston protection in Bentley vehicles.',
                    'url': 'bentley-parts-specialist.com'
                }
            ]
        elif any(fuel_term in query.lower() for fuel_term in ['fuel', 'pump']):
            simulated_results = [
                {
                    'title': 'Screw Type Fuel Pump for Automotive Applications',
                    'snippet': 'Positive displacement fuel delivery system component for luxury vehicles.',
                    'url': 'fuel-systems-pro.com'
                }
            ]
        else:
            # Generic automotive part result
            simulated_results = [
                {
                    'title': f'Automotive Part {query}',
                    'snippet': 'Professional automotive component for vehicle maintenance and repair.',
                    'url': 'automotive-parts.com'
                }
            ]
            
        return simulated_results
    
    def expand_acronyms(self, text):
        """Expand automotive acronyms in context"""
        if not text:
            return text
            
        expanded_text = text
        for acronym, expansion in self.acronym_mapping.items():
            # Only expand if acronym appears as whole word
            pattern = r'\b' + re.escape(acronym) + r'\b'
            replacement = f"{acronym} ({expansion})"
            expanded_text = re.sub(pattern, replacement, expanded_text, flags=re.IGNORECASE)
            
        return expanded_text
    
    def categorize_part(self, description, additional_info=""):
        """Categorize part using description and additional info"""
        combined_text = f"{description} {additional_info}".lower()
        
        # Category keywords mapping
        category_keywords = {
            'brake': ['brake', 'caliper', 'pad', 'disc', 'rotor', 'seal', 'dust boot'],
            'engine': ['fuel', 'pump', 'injection', 'manifold', 'valve', 'piston'],
            'suspension': ['suspension', 'spring', 'damper', 'strut', 'bushing'],
            'electrical': ['sensor', 'switch', 'ecu', 'module', 'wiring'],
            'cooling': ['radiator', 'coolant', 'thermostat', 'fan'],
            'transmission': ['transmission', 'gearbox', 'clutch', 'differential'],
            'exhaust': ['exhaust', 'muffler', 'catalytic', 'dpf'],
            'body': ['body', 'panel', 'trim', 'bumper', 'door'],
            'interior': ['interior', 'seat', 'dashboard', 'console']
        }
        
        for category, keywords in category_keywords.items():
            if any(keyword in combined_text for keyword in keywords):
                if category in self.categories:
                    return self.categories[category]['main'], self.categories[category]['sub']
        
        # Default category
        return 'General', 'Miscellaneous'
    
    def clean_description(self, raw_description):
        """Optimize description following function-first naming conventions"""
        if not raw_description:
            return ""
            
        cleaned = raw_description.strip()
        
        # Remove subjective words
        subjective_words = ['vintage', 'luxury', 'premium', 'classic', 'authentic', 'original']
        for word in subjective_words:
            cleaned = re.sub(rf'\b{word}\b', '', cleaned, flags=re.IGNORECASE)
        
        # Function-first optimization examples
        function_patterns = [
            (r'pump fuel screw type', 'screw type fuel pump'),
            (r'seal dust boot', 'dust boot seal'),
            (r'sensor position throttle', 'throttle position sensor'),
            (r'valve control idle air', 'idle air control valve')
        ]
        
        for pattern, replacement in function_patterns:
            cleaned = re.sub(pattern, replacement, cleaned, flags=re.IGNORECASE)
        
        # Clean up extra spaces
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        return cleaned.title()
    
    def clean_additional_info(self, raw_text):
        """Clean additional info by removing website names, URLs, and marketing language"""
        if not raw_text:
            return ""
            
        cleaned_text = raw_text
        
        # Remove website names and URLs
        website_patterns = [
            r'Flying Spares', r'IntroCar', r'Rolls-Royce Heritage',
            r'https?://\S+', r'\b\w+\.(com|co\.uk|org)\b',
            r'IntrocarFlying Spares', r'Premium Rolls-Royce & Bentley Parts',
            r'IntrocarFlying', r'Flying SparesIntroCar'
        ]
        
        for pattern in website_patterns:
            cleaned_text = re.sub(pattern, '', cleaned_text, flags=re.IGNORECASE)
        
        # Remove marketing phrases
        marketing_phrases = [
            r'Premium \w+', r'Authentic \w+', r'Classic specification',
            r'Original equipment', r'OEM quality', r'Genuine \w+'
        ]
        
        for phrase in marketing_phrases:
            cleaned_text = re.sub(phrase, '', cleaned_text, flags=re.IGNORECASE)
        
        # Clean up formatting
        cleaned_text = re.sub(r'\s+', ' ', cleaned_text).strip()
        cleaned_text = re.sub(r'\.+', '.', cleaned_text)  # Remove multiple periods
        cleaned_text = re.sub(r'\s*\|\s*', ' ', cleaned_text)  # Remove pipe separators
        
        return cleaned_text
    
    def extract_quantity_info(self, text):
        """Extract quantity information like 'per car', 'per wheel', etc."""
        if not text:
            return ""
            
        quantity_patterns = [
            r'(\d+)\s*per\s*(car|vehicle|wheel|axle|side|application)',
            r'quantity\s*required\s*:?\s*(\d+)',
            r'(\d+)\s*piece[s]?\s*required',
            r'set\s*of\s*(\d+)',
            r'pair\s*\((\d+)\)',
            r'(\d+)\s*units?\s*needed'
        ]
        
        for pattern in quantity_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if len(match.groups()) == 2:
                    return f"{match.group(1)} per {match.group(2)}"
                else:
                    return match.group(1)
        
        return ""
    
    def audit_sku(self, sku_data):
        """Main audit function implementing the complete research methodology"""
        try:
            sku = sku_data.get('sku', '').strip()
            if not sku:
                raise ValueError("SKU is required")
            
            description = sku_data.get('description', '').strip()
            additional_info = sku_data.get('additional_info', '').strip()
            number_required = sku_data.get('number_required', '').strip()
            
            # Step 1: Web search for the SKU
            search_results = self.web_search(sku)
            
            # Step 2: Synthesize information from multiple sources
            synthesized_description = description
            synthesized_additional_info = additional_info
            
            if search_results:
                # Extract and clean information from search results
                search_content = []
                for result in search_results:
                    content = f"{result.get('title', '')} {result.get('snippet', '')}"
                    search_content.append(content)
                
                # If no existing description, create one from search results
                if not synthesized_description and search_content:
                    synthesized_description = self.extract_description_from_search(search_content[0])
                
                # Enhance additional info with search results
                if search_content:
                    enhanced_info = self.synthesize_additional_info(search_content, additional_info)
                    synthesized_additional_info = enhanced_info
            
            # Step 3: Apply cleaning and enhancement rules
            cleaned_description = self.clean_description(synthesized_description)
            cleaned_additional_info = self.clean_additional_info(synthesized_additional_info)
            
            # Step 4: Expand acronyms
            cleaned_additional_info = self.expand_acronyms(cleaned_additional_info)
            
            # Step 5: Extract quantity information
            if not number_required:
                number_required = self.extract_quantity_info(cleaned_additional_info)
            
            # Step 6: Categorize the part
            main_category, sub_category = self.categorize_part(cleaned_description, cleaned_additional_info)
            
            # Return results in exact required format
            result = {
                'sku': sku,
                'description': cleaned_description,
                'additional_info': cleaned_additional_info,
                'number_required': number_required,
                'main_category': main_category,
                'sub_category': sub_category,
                'timestamp': datetime.now().isoformat(),
                'sources_used': len(search_results)
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error auditing SKU {sku_data.get('sku', 'unknown')}: {e}")
            raise
    
    def extract_description_from_search(self, search_content):
        """Extract a clean description from search results"""
        if not search_content:
            return ""
            
        # Extract the most relevant part name from title/snippet
        content = search_content.lower()
        
        # Common patterns for part descriptions
        part_patterns = [
            r'([\w\s]+(?:seal|pump|valve|sensor|switch|filter|bearing|gasket|hose|belt))',
            r'([\w\s]+(?:caliper|brake|suspension|engine|transmission)[\w\s]*)',
            r'^([^-|]+)(?:-|\|)',  # Everything before first dash or pipe
        ]
        
        for pattern in part_patterns:
            match = re.search(pattern, content)
            if match:
                description = match.group(1).strip()
                return self.clean_description(description)
        
        # Fallback: use first few words
        words = search_content.split()[:5]
        return ' '.join(words).strip()
    
    def synthesize_additional_info(self, search_contents, existing_info=""):
        """Synthesize additional information from multiple sources"""
        all_content = existing_info + " " + " ".join(search_contents)
        
        # Extract key information while avoiding direct copying
        key_info = []
        
        # Look for fitment information
        fitment_pattern = r'(fits?\s+[\w\s]+(?:models?|vehicles?|years?)[\w\s,\-0-9]+)'
        fitment_matches = re.findall(fitment_pattern, all_content, re.IGNORECASE)
        for match in fitment_matches[:2]:  # Limit to first 2 matches
            key_info.append(match.strip())
        
        # Look for technical specifications
        tech_patterns = [
            r'(designed for [\w\s]+)',
            r'(used (?:for|in) [\w\s]+)',
            r'(prevents? [\w\s]+)',
            r'(controls? [\w\s]+)',
            r'(located [\w\s]+)'
        ]
        
        for pattern in tech_patterns:
            matches = re.findall(pattern, all_content, re.IGNORECASE)
            for match in matches[:1]:  # One match per pattern
                key_info.append(match.strip())
        
        # Combine and clean
        synthesized = ". ".join(key_info)
        return self.clean_additional_info(synthesized)

# Initialize the auditor
auditor = SKUAuditor()

@app.route('/')
def index():
    """Main application page"""
    return render_template('index.html')

@app.route('/audit', methods=['POST'])
def audit_single_sku():
    """Audit a single SKU"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
            
        result = auditor.audit_sku(data)
        
        # Save to backup
        save_audit_result(result)
        
        return jsonify({'success': True, 'result': result})
        
    except Exception as e:
        logger.error(f"Error in single SKU audit: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/audit-batch', methods=['POST'])
def audit_batch():
    """Process batch CSV upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
            
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
            
        if not file.filename.lower().endswith('.csv'):
            return jsonify({'error': 'File must be CSV format'}), 400
        
        # Read CSV file
        df = pd.read_csv(file)
        
        # Validate required columns
        required_columns = ['sku']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return jsonify({'error': f'Missing required columns: {missing_columns}'}), 400
        
        results = []
        errors = []
        
        for index, row in df.iterrows():
            try:
                sku_data = {
                    'sku': str(row.get('sku', '')),
                    'description': str(row.get('description', '')),
                    'additional_info': str(row.get('additional_info', '')),
                    'number_required': str(row.get('number_required', '')),
                    'main_category': str(row.get('main_category', '')),
                    'sub_category': str(row.get('sub_category', ''))
                }
                
                result = auditor.audit_sku(sku_data)
                results.append(result)
                
                # Save individual result
                save_audit_result(result)
                
            except Exception as e:
                error_msg = f"Row {index + 1}: {str(e)}"
                errors.append(error_msg)
                logger.error(error_msg)
        
        return jsonify({
            'success': True, 
            'results': results, 
            'errors': errors,
            'total_processed': len(results),
            'total_errors': len(errors)
        })
        
    except Exception as e:
        logger.error(f"Error in batch audit: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/download-results')
def download_results():
    """Download all audit results as CSV"""
    try:
        # Create CSV file with all results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"sku_audit_results_{timestamp}.csv"
        
        # Get recent results from backup
        results = load_recent_results()
        
        if not results:
            return jsonify({'error': 'No results to download'}), 404
        
        # Create temporary CSV file
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv')
        
        fieldnames = ['sku', 'description', 'additional_info', 'number_required', 
                     'main_category', 'sub_category', 'timestamp', 'sources_used']
        
        writer = csv.DictWriter(temp_file, fieldnames=fieldnames)
        writer.writeheader()
        
        for result in results:
            writer.writerow(result)
        
        temp_file.close()
        
        return send_file(temp_file.name, as_attachment=True, download_name=filename, mimetype='text/csv')
        
    except Exception as e:
        logger.error(f"Error downloading results: {e}")
        return jsonify({'error': str(e)}), 500

def save_audit_result(result):
    """Save audit result to backup file"""
    try:
        backup_file = 'audit_backup.json'
        
        # Load existing results
        if os.path.exists(backup_file):
            with open(backup_file, 'r') as f:
                results = json.load(f)
        else:
            results = []
        
        # Add new result
        results.append(result)
        
        # Keep only last 1000 results
        if len(results) > 1000:
            results = results[-1000:]
        
        # Save back to file
        with open(backup_file, 'w') as f:
            json.dump(results, f, indent=2)
            
    except Exception as e:
        logger.error(f"Error saving audit result: {e}")

def load_recent_results(limit=100):
    """Load recent audit results from backup"""
    try:
        backup_file = 'audit_backup.json'
        
        if os.path.exists(backup_file):
            with open(backup_file, 'r') as f:
                results = json.load(f)
                return results[-limit:]  # Return most recent results
        
        return []
        
    except Exception as e:
        logger.error(f"Error loading results: {e}")
        return []

if __name__ == '__main__':
    # Create directories if they don't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    # Run the application
    port = int(os.environ.get('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=False)