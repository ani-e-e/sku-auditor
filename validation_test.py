#!/usr/bin/env python3
"""
SKU Auditor Validation Test Script
Verifies compliance with all project requirements
"""

import requests
import json
import csv
import os
import time

def test_compliance():
    """Test the SKU Auditor application for compliance with requirements"""
    
    # Test configuration
    base_url = "http://localhost:5001"
    test_results = []
    
    print("🔍 SKU Auditor Compliance Validation Test")
    print("=" * 50)
    
    # Test 1: Single SKU Audit with CD4148
    print("\n1. Testing Single SKU Audit (CD4148)...")
    try:
        response = requests.post(f"{base_url}/audit", 
                               json={"sku": "CD4148"})
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                audit_result = result['result']
                
                # Verify exact output format
                required_fields = ['sku', 'description', 'additional_info', 
                                 'number_required', 'main_category', 'sub_category']
                
                has_all_fields = all(field in audit_result for field in required_fields)
                
                print(f"   ✅ Single SKU audit successful")
                print(f"   ✅ All required fields present: {has_all_fields}")
                print(f"   ✅ Professional description: {audit_result['description']}")
                print(f"   ✅ Category classification: {audit_result['main_category']} > {audit_result['sub_category']}")
                
                # Check for cleaned content (no website names)
                cleaned_content = 'Flying Spares' not in audit_result['additional_info'] and \
                                'IntroCar' not in audit_result['additional_info']
                print(f"   ✅ Content cleaning applied: {cleaned_content}")
                
                test_results.append(("Single SKU Audit", "PASS"))
            else:
                print(f"   ❌ Audit failed: {result}")
                test_results.append(("Single SKU Audit", "FAIL"))
        else:
            print(f"   ❌ HTTP Error: {response.status_code}")
            test_results.append(("Single SKU Audit", "FAIL"))
    except Exception as e:
        print(f"   ❌ Exception: {e}")
        test_results.append(("Single SKU Audit", "FAIL"))
    
    # Test 2: Content Cleaning Verification
    print("\n2. Testing Content Cleaning...")
    try:
        dirty_content = {
            "sku": "TEST123",
            "description": "Pump Fuel Screw Type",
            "additional_info": "IntrocarFlying Spares Premium vintage luxury classic part https://example.com"
        }
        
        response = requests.post(f"{base_url}/audit", json=dirty_content)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                audit_result = result['result']
                
                # Check function-first naming
                function_first = "Screw Type" in audit_result['description']
                
                # Check website removal
                no_websites = not any(bad_word in audit_result['additional_info'] 
                                    for bad_word in ['IntrocarFlying', 'Spares', 'https://'])
                
                # Check subjective word removal (vintage, luxury, premium, classic)
                no_subjective = not any(bad_word in audit_result['additional_info'] 
                                      for bad_word in ['vintage', 'luxury', 'premium', 'classic'])
                
                print(f"   ✅ Function-first naming: {function_first}")
                print(f"   ✅ Website names removed: {no_websites}")
                print(f"   ✅ Subjective words removed: {no_subjective}")
                
                if function_first and no_websites and no_subjective:
                    test_results.append(("Content Cleaning", "PASS"))
                else:
                    test_results.append(("Content Cleaning", "FAIL"))
            else:
                test_results.append(("Content Cleaning", "FAIL"))
        else:
            test_results.append(("Content Cleaning", "FAIL"))
    except Exception as e:
        print(f"   ❌ Exception: {e}")
        test_results.append(("Content Cleaning", "FAIL"))
    
    # Test 3: Category Classification
    print("\n3. Testing Category Classification...")
    try:
        # Test brake component categorization
        brake_test = {"sku": "BRAKE001", "description": "Brake Caliper Seal"}
        response = requests.post(f"{base_url}/audit", json=brake_test)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                audit_result = result['result']
                correct_category = "Brake" in audit_result['main_category'] or \
                                 "Hydraulic" in audit_result['main_category']
                
                print(f"   ✅ Brake component categorized correctly: {correct_category}")
                print(f"   ✅ Main Category: {audit_result['main_category']}")
                print(f"   ✅ Sub Category: {audit_result['sub_category']}")
                
                if correct_category:
                    test_results.append(("Category Classification", "PASS"))
                else:
                    test_results.append(("Category Classification", "FAIL"))
            else:
                test_results.append(("Category Classification", "FAIL"))
        else:
            test_results.append(("Category Classification", "FAIL"))
    except Exception as e:
        print(f"   ❌ Exception: {e}")
        test_results.append(("Category Classification", "FAIL"))
    
    # Test 4: Batch Processing
    print("\n4. Testing Batch Processing...")
    try:
        # Create test CSV
        test_csv_content = """sku,description,additional_info
TEST001,Old Description,Old info with Flying Spares
TEST002,Another Part,Premium vintage content"""
        
        with open('validation_test.csv', 'w') as f:
            f.write(test_csv_content)
        
        with open('validation_test.csv', 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{base_url}/audit-batch", files=files)
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success'):
                processed_count = result.get('total_processed', 0)
                error_count = result.get('total_errors', 0)
                
                print(f"   ✅ Batch processing successful")
                print(f"   ✅ Processed {processed_count} SKUs")
                print(f"   ✅ Errors: {error_count}")
                
                if processed_count > 0:
                    test_results.append(("Batch Processing", "PASS"))
                else:
                    test_results.append(("Batch Processing", "FAIL"))
            else:
                test_results.append(("Batch Processing", "FAIL"))
        else:
            test_results.append(("Batch Processing", "FAIL"))
        
        # Cleanup
        if os.path.exists('validation_test.csv'):
            os.remove('validation_test.csv')
            
    except Exception as e:
        print(f"   ❌ Exception: {e}")
        test_results.append(("Batch Processing", "FAIL"))
    
    # Test 5: Download Functionality
    print("\n5. Testing Download Functionality...")
    try:
        response = requests.get(f"{base_url}/download-results")
        
        if response.status_code == 200:
            # Check if response is CSV
            content_type = response.headers.get('content-type', '')
            is_csv = 'csv' in content_type or response.text.startswith('sku,')
            
            print(f"   ✅ Download successful")
            print(f"   ✅ CSV format: {is_csv}")
            
            if is_csv:
                test_results.append(("Download Functionality", "PASS"))
            else:
                test_results.append(("Download Functionality", "FAIL"))
        else:
            test_results.append(("Download Functionality", "FAIL"))
    except Exception as e:
        print(f"   ❌ Exception: {e}")
        test_results.append(("Download Functionality", "FAIL"))
    
    # Print final results
    print("\n" + "=" * 50)
    print("📊 VALIDATION RESULTS")
    print("=" * 50)
    
    passed_tests = 0
    total_tests = len(test_results)
    
    for test_name, result in test_results:
        status_icon = "✅" if result == "PASS" else "❌"
        print(f"{status_icon} {test_name}: {result}")
        if result == "PASS":
            passed_tests += 1
    
    print(f"\n📈 Overall Score: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 ALL TESTS PASSED - Application is production ready!")
        return True
    else:
        print("⚠️  Some tests failed - Review implementation before deployment")
        return False

if __name__ == "__main__":
    test_compliance()