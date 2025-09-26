# SKU Auditor Pro - Professional Automotive Parts Research System

A professional web application for auditing and enhancing automotive part SKUs using verified web sources and industry standards.

## Features

### Core Functionality
- **Single SKU Audit**: Research and enhance individual SKUs with professional automotive terminology
- **Batch CSV Processing**: Process multiple SKUs simultaneously via CSV upload
- **Multi-source Verification**: Cross-reference information from multiple verified sources
- **Professional Categorization**: Automatic categorization using automotive industry standards
- **Content Synthesis**: Combine information from verified sources without direct copying
- **Acronym Expansion**: Expand automotive acronyms in context (PAS, ABS, ECU, etc.)

### Research Methodology
1. **Initial Search**: Web search for the provided SKU
2. **Secondary Search**: If no results, search "SKU + bentley" 
3. **Multi-source Verification**: Cross-reference multiple sources for accuracy
4. **Content Synthesis**: Combine information from verified sources
5. **No Assumptions Rule**: Only use verified content, never make assumptions

### Content Enhancement Rules
- **Function-first Naming**: Optimize descriptions (e.g., "Pump Fuel Screw Type" → "Screw Type Fuel Pump")
- **Professional Terminology**: Automotive industry terms only
- **Remove Subjective Words**: No "vintage," "luxury," "premium," "classic"
- **Clean Marketing Content**: Remove website names, URLs, repetitive marketing phrases
- **Quantity Extraction**: Find "per car," "per wheel," "per application" information

## Required Output Format

Every audit result follows this exact format:

1. **SKU**: [Part number]
2. **Description**: [Improved title - function-focused]
3. **Additional info**: [Synthesized summary from multiple sources - no direct copying, expand acronyms]
4. **Number required**: [Quantity per car/wheel/application]
5. **Main Category**: [From category lookup table]
6. **Sub Category**: [From category lookup table]

## Installation & Setup

### Prerequisites
- Python 3.11+
- pip package manager

### Local Development
```bash
# Clone the repository
git clone <repository-url>
cd sku-auditor

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py

# Access at http://localhost:5000
```

### Docker Deployment
```bash
# Build Docker image
docker build -t sku-auditor .

# Run container
docker run -p 5000:5000 sku-auditor
```

## Usage

### Single SKU Audit
1. Navigate to the "Single SKU Audit" tab
2. Enter the SKU (required)
3. Optionally provide existing information to enhance
4. Click "Research & Enhance SKU"
5. Review the enhanced results in the standard format

### Batch Processing
1. Navigate to the "Batch Processing" tab
2. Upload a CSV file with required columns:
   - `sku` (required)
   - `description` (optional)
   - `additional_info` (optional)
   - `number_required` (optional)
   - `main_category` (optional)
   - `sub_category` (optional)
3. Click "Process Batch CSV"
4. Review results and download enhanced CSV

### Download Results
1. Navigate to the "Download Results" tab
2. Click "Download All Results (CSV)"
3. Receive timestamped CSV file with all processed SKUs

## Category Classification System

The application uses a comprehensive automotive parts categorization system defined in `categories_lookup.csv`:

### Main Categories
- **Brakes & Hydraulics**: Brake systems, calipers, pads, hydraulic components
- **Engine**: Fuel systems, cooling, belts, gaskets, engine components
- **Suspension & Steering**: Suspension components, steering systems, bushings
- **Electrical**: Sensors, modules, wiring, lighting, ignition
- **Transmission**: Gearbox components, clutch, drivetrain
- **Exhaust**: Exhaust systems, catalytic converters, mufflers
- **Body & Trim**: Exterior, interior, glass, mirrors, fasteners
- **Climate Control**: HVAC systems, air conditioning
- **Wheels & Tires**: Wheel and tire components
- **Maintenance**: Filters, fluids, service items

## Content Cleaning Examples

### Before (Raw Input)
```
"Additional info: A screw type fuel pump designed for positive displacement fuel delivery. IntrocarFlying Spares This part was discontinued by Bentley Motors. Pump Fuel Screw Type (3Z0201037) | Premium Rolls-Royce & Bentley Parts | IntroCar"
```

### After (Cleaned Output)
```
"Additional info: A screw type fuel pump designed for positive displacement fuel delivery. This part was discontinued by Bentley Motors."
```

## API Endpoints

### POST /audit
Audit a single SKU
```json
{
  "sku": "CD4148",
  "description": "",
  "additional_info": "",
  "number_required": "",
  "main_category": "",
  "sub_category": ""
}
```

### POST /audit-batch
Process batch CSV upload
- Accepts multipart/form-data with CSV file
- Returns processed results and error reports

### GET /download-results
Download all audit results as CSV
- Returns timestamped CSV file
- Includes all processed SKUs with enhanced information

## Data Management

### Backup System
- All audit results automatically saved to `audit_backup.json`
- Maintains last 1000 processed SKUs
- Timestamped entries for audit trail

### Security Features
- Input validation and sanitization
- File upload restrictions (CSV only, 16MB max)
- Content cleaning to remove malicious patterns
- Non-root Docker container execution

## Quality Standards

### Research Compliance
✅ Multi-source verification required  
✅ No assumptions or fabricated content  
✅ Professional automotive terminology only  
✅ Function-first description optimization  
✅ Marketing content removal  
✅ Acronym expansion in context  

### Technical Compliance
✅ Exact output format adherence  
✅ Category lookup table integration  
✅ Comprehensive error handling  
✅ Batch processing capabilities  
✅ CSV backup system  
✅ Production-ready deployment  

## Deployment

### Render Deployment
1. Connect your GitHub repository to Render
2. Use the provided `render.yaml` configuration
3. Set environment variables if needed
4. Deploy automatically from main branch

### Environment Variables
- `FLASK_ENV`: Set to "production" for production deployment
- `PORT`: Automatically set by Render (defaults to 5000 locally)
- `WEB_SEARCH_API_KEY`: Optional API key for production web search

## File Structure
```
sku-auditor/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── Dockerfile            # Container configuration
├── render.yaml           # Render deployment config
├── categories_lookup.csv # Category reference data
├── templates/
│   └── index.html        # Web interface
├── audit_backup.json    # Auto-generated backup file
└── README.md            # This documentation
```

## Sample Results

### Input: SKU CD4148
```
1) SKU: CD4148
2) Description: Rear Caliper Small Piston Dust Seal
3) Additional info: Also referred to as a rubber boot seal and used for the rear brake caliper to prevent contamination of the piston mechanism.
4) Number required: [Research required - not found]
5) Main Category: Brakes & Hydraulics
6) Sub Category: Brake Caliper
```

## Support & Maintenance

### Monitoring
- Application logs available in production environment
- Error tracking and reporting built-in
- Performance monitoring via response times

### Updates
- Version controlled via Git
- Automated deployment from main branch
- Database-free architecture for easy scaling

## License

Professional automotive parts research system developed for production use.

---

For technical support or feature requests, please refer to the application documentation or contact the development team.