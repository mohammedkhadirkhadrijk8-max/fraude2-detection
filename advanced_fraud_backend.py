"""
Sparkov Advanced Fraud Detection - Credit Card Validation & Analysis Backend
With Credit Card Details Input, Enhanced ML, and Real-time Risk Assessment
"""

import os
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from math import radians, cos, sin, asin, sqrt
import logging
import re
import hashlib
from flask import Flask, request, jsonify
from flask_cors import CORS
# sklearn/xgboost/pickle not needed - using simulated model
# from sklearn.preprocessing import StandardScaler
# from xgboost import XGBClassifier
# import pickle

# ============================================================================
# LOGGING
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# CREDIT CARD VALIDATION
# ============================================================================

class CreditCardValidator:
    """Validate and analyze credit card details"""
    
    @staticmethod
    def luhn_check(card_number: str) -> bool:
        """Validate credit card using Luhn algorithm"""
        card_number = re.sub(r'\D', '', card_number)
        if len(card_number) < 13 or len(card_number) > 19:
            return False
        
        digits = [int(d) for d in card_number]
        checksum = 0
        
        for i, digit in enumerate(reversed(digits)):
            if i % 2 == 1:
                digit *= 2
                if digit > 9:
                    digit -= 9
            checksum += digit
        
        return checksum % 10 == 0
    
    @staticmethod
    def get_card_type(card_number: str) -> str:
        """Detect card type from card number"""
        card_number = re.sub(r'\D', '', card_number)
        
        patterns = {
            'VISA': r'^4[0-9]{12}(?:[0-9]{3})?$',
            'MASTERCARD': r'^5[1-5][0-9]{14}$',
            'AMEX': r'^3[47][0-9]{13}$',
            'DISCOVER': r'^6(?:011|5[0-9]{2})[0-9]{12}$',
            'DINERS': r'^3(?:0[0-5]|[68][0-9])[0-9]{11}$',
        }
        
        for card_type, pattern in patterns.items():
            if re.match(pattern, card_number):
                return card_type
        
        return 'UNKNOWN'
    
    @staticmethod
    def get_bin(card_number: str) -> str:
        """Extract BIN (Bank Identification Number) - first 6 digits"""
        return re.sub(r'\D', '', card_number)[:6]
    
    @staticmethod
    def validate_cvv(cvv: str, card_type: str) -> bool:
        """Validate CVV length based on card type"""
        cvv = re.sub(r'\D', '', cvv)
        
        if card_type == 'AMEX':
            return len(cvv) == 4
        else:
            return len(cvv) == 3
    
    @staticmethod
    def validate_expiry(month: int, year: int) -> bool:
        """Validate expiry date"""
        now = datetime.now()
        current_year = now.year
        current_month = now.month
        
        # Check if expired
        if year < current_year:
            return False
        if year == current_year and month < current_month:
            return False
        
        # Check valid month
        if month < 1 or month > 12:
            return False
        
        # Check not too far in future (max 20 years)
        if year > current_year + 20:
            return False
        
        return True
    
    @staticmethod
    def mask_card_number(card_number: str) -> str:
        """Mask credit card number for display"""
        card_number = re.sub(r'\D', '', card_number)
        return f"{'*' * (len(card_number) - 4)}{card_number[-4:]}"


# ============================================================================
# ADVANCED FRAUD DETECTION FEATURES
# ============================================================================

class AdvancedFraudFeatures:
    """Calculate advanced fraud detection features"""
    
    def __init__(self):
        self.scaler = None  # StandardScaler not needed for simulated model
    
    def calculate_velocity_score(self, 
                                transaction_count: int,
                                time_window_minutes: int = 60) -> float:
        """
        Calculate card velocity score
        Higher transactions in short time = higher fraud risk
        """
        if time_window_minutes <= 0:
            return 0.0
        
        transactions_per_hour = (transaction_count / time_window_minutes) * 60
        
        # Risk increases exponentially with velocity
        if transactions_per_hour > 10:
            return 0.9
        elif transactions_per_hour > 5:
            return 0.7
        elif transactions_per_hour > 2:
            return 0.4
        else:
            return 0.1
    
    def calculate_geographic_risk(self,
                                 current_lat: float,
                                 current_lon: float,
                                 previous_lat: float,
                                 previous_lon: float,
                                 minutes_elapsed: int) -> float:
        """
        Calculate geographic risk
        Card used in two distant locations too quickly = fraud risk
        """
        if minutes_elapsed <= 0:
            return 0.0
        
        # Calculate distance
        distance = self.haversine_distance(previous_lat, previous_lon, 
                                           current_lat, current_lon)
        
        # Average plane speed is ~500 mph, fastest trains ~200 mph
        max_feasible_distance = (minutes_elapsed / 60) * 500
        
        if distance > max_feasible_distance:
            return 0.95
        elif distance > max_feasible_distance * 0.8:
            return 0.75
        elif distance > max_feasible_distance * 0.5:
            return 0.4
        else:
            return 0.1
    
    def calculate_amount_anomaly(self,
                                 current_amount: float,
                                 avg_amount: float,
                                 std_amount: float) -> float:
        """
        Calculate amount anomaly score
        Transaction amount significantly different from average = risk
        """
        if std_amount == 0:
            return 0.0
        
        z_score = abs((current_amount - avg_amount) / std_amount)
        
        if z_score > 4:
            return 0.9
        elif z_score > 3:
            return 0.75
        elif z_score > 2:
            return 0.5
        elif z_score > 1:
            return 0.2
        else:
            return 0.0
    
    def calculate_merchant_risk(self,
                               merchant_category: str,
                               historical_fraud_rate: float) -> float:
        """
        Calculate merchant category risk
        Certain categories have higher fraud rates
        """
        high_risk_categories = [
            'online_gambling', 'adult_content', 'crypto', 'forex',
            'wire_transfer', 'money_transfer'
        ]
        
        medium_risk_categories = [
            'online_shopping', 'travel', 'entertainment', 'digital_goods'
        ]
        
        if merchant_category in high_risk_categories:
            base_score = 0.7
        elif merchant_category in medium_risk_categories:
            base_score = 0.4
        else:
            base_score = 0.1
        
        # Adjust based on historical fraud rate
        adjusted_score = base_score * (1 + historical_fraud_rate)
        return min(adjusted_score, 1.0)
    
    def calculate_time_anomaly(self, hour: int, day_of_week: int) -> float:
        """
        Calculate time-based anomaly
        Transactions at unusual times = risk
        """
        # High risk times: 2-5 AM
        if 2 <= hour <= 5:
            base_score = 0.6
        # Medium risk times: 11 PM - 2 AM, 5-7 AM
        elif (23 <= hour or hour <= 1) or (5 <= hour <= 7):
            base_score = 0.3
        else:
            base_score = 0.1
        
        # Weekend anomaly
        if day_of_week in [5, 6]:  # Saturday, Sunday
            base_score += 0.1
        
        return min(base_score, 1.0)
    
    def calculate_bin_risk(self, bin_number: str, is_known_bin: bool) -> float:
        """
        Calculate BIN (Bank Identification Number) risk
        Unknown BINs = higher risk
        """
        if is_known_bin:
            return 0.1
        else:
            return 0.5
    
    @staticmethod
    def haversine_distance(lat1: float, lon1: float, 
                          lat2: float, lon2: float) -> float:
        """Calculate distance in miles"""
        try:
            lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
            c = 2 * asin(sqrt(a))
            return 3959 * c  # miles
        except:
            return 0.0
    
    def calculate_confidence_score(self, fraud_probability: float) -> float:
        """
        Calculate model confidence in prediction
        Based on how close probability is to decision boundary (0.5)
        """
        distance_from_boundary = abs(fraud_probability - 0.5) * 2
        confidence = (distance_from_boundary ** 1.5) * 100
        return min(confidence, 100.0)


# ============================================================================
# FLASK APP & ROUTES
# ============================================================================

app = Flask(__name__)
CORS(app)

fraud_detector = AdvancedFraudFeatures()
card_validator = CreditCardValidator()

# ============================================================================
# SIMULATED ML MODEL (Replace with actual trained model)
# ============================================================================

class FraudDetectionModel:
    """Simulated fraud detection model"""
    
    def predict(self, features: Dict) -> Tuple[float, Dict]:
        """
        Predict fraud probability and risk factors
        Returns: (fraud_probability, risk_breakdown)
        """
        # Calculate weighted fraud score
        fraud_score = (
            features.get('velocity_score', 0) * 0.15 +
            features.get('geographic_risk', 0) * 0.20 +
            features.get('amount_anomaly', 0) * 0.15 +
            features.get('merchant_risk', 0) * 0.15 +
            features.get('time_anomaly', 0) * 0.10 +
            features.get('bin_risk', 0) * 0.15 +
            features.get('cvv_risk', 0) * 0.10
        )
        
        # Normalize to 0-1
        fraud_probability = max(0, min(fraud_score, 1.0))
        
        risk_breakdown = {
            'velocity': features.get('velocity_score', 0) * 100,
            'geographic': features.get('geographic_risk', 0) * 100,
            'amount': features.get('amount_anomaly', 0) * 100,
            'merchant': features.get('merchant_risk', 0) * 100,
            'time': features.get('time_anomaly', 0) * 100,
            'bin': features.get('bin_risk', 0) * 100,
            'cvv': features.get('cvv_risk', 0) * 100,
        }
        
        return fraud_probability, risk_breakdown

model = FraudDetectionModel()

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({
        'status': 'healthy',
        'model': 'advanced_fraud_detection_v2',
        'timestamp': datetime.now().isoformat()
    }), 200

@app.route('/api/validate-card', methods=['POST'])
def validate_card():
    """Validate credit card details"""
    try:
        data = request.json
        
        card_number = data.get('cardNumber', '').strip()
        cvv = data.get('cvv', '').strip()
        expiry_month = data.get('expiryMonth', 0)
        expiry_year = data.get('expiryYear', 0)
        
        errors = []
        
        # Validate card number
        if not card_number:
            errors.append('Card number is required')
        elif not card_validator.luhn_check(card_number):
            errors.append('Invalid card number')
        
        # Get card type
        card_type = card_validator.get_card_type(card_number)
        
        # Validate CVV
        if not cvv:
            errors.append('CVV is required')
        elif not card_validator.validate_cvv(cvv, card_type):
            errors.append(f'Invalid CVV for {card_type}')
        
        # Validate expiry
        if not card_validator.validate_expiry(expiry_month, expiry_year):
            errors.append('Card is expired or expiry date is invalid')
        
        if errors:
            return jsonify({
                'valid': False,
                'errors': errors,
                'card_type': card_type,
                'masked_number': card_validator.mask_card_number(card_number)
            }), 400
        
        return jsonify({
            'valid': True,
            'card_type': card_type,
            'bin': card_validator.get_bin(card_number),
            'masked_number': card_validator.mask_card_number(card_number),
            'errors': []
        }), 200
    
    except Exception as e:
        logger.error(f"Card validation error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/detect-fraud', methods=['POST'])
def detect_fraud():
    """Detect fraud in credit card transaction"""
    try:
        data = request.json
        
        # Validate card first
        card_number = data.get('cardNumber', '').strip()
        cvv = data.get('cvv', '').strip()
        expiry_month = data.get('expiryMonth', 0)
        expiry_year = data.get('expiryYear', 0)
        
        if not card_validator.luhn_check(card_number):
            return jsonify({'error': 'Invalid card number'}), 400
        
        card_type = card_validator.get_card_type(card_number)
        
        if not card_validator.validate_cvv(cvv, card_type):
            return jsonify({'error': 'Invalid CVV'}), 400
        
        if not card_validator.validate_expiry(expiry_month, expiry_year):
            return jsonify({'error': 'Card is expired'}), 400
        
        # Extract transaction data
        amount = float(data.get('amount', 0))
        merchant = data.get('merchant', 'UNKNOWN')
        merchant_category = data.get('merchantCategory', 'general')
        latitude = float(data.get('latitude', 0))
        longitude = float(data.get('longitude', 0))
        cardholder_name = data.get('cardholderName', '')
        
        # Calculate fraud features
        features = {
            'velocity_score': fraud_detector.calculate_velocity_score(
                data.get('transactionCount', 1)
            ),
            'geographic_risk': fraud_detector.calculate_geographic_risk(
                latitude, longitude,
                data.get('previousLatitude', latitude),
                data.get('previousLongitude', longitude),
                data.get('minutesSinceLast', 1440)
            ),
            'amount_anomaly': fraud_detector.calculate_amount_anomaly(
                amount,
                data.get('avgAmount', amount),
                data.get('stdAmount', amount * 0.5)
            ),
            'merchant_risk': fraud_detector.calculate_merchant_risk(
                merchant_category,
                data.get('merchantFraudRate', 0.05)
            ),
            'time_anomaly': fraud_detector.calculate_time_anomaly(
                datetime.now().hour,
                datetime.now().weekday()
            ),
            'bin_risk': fraud_detector.calculate_bin_risk(
                card_validator.get_bin(card_number),
                data.get('isKnownBin', True)
            ),
            'cvv_risk': 0.1 if cvv else 0.5,  # CVV matched = lower risk
        }
        
        # Get prediction
        fraud_probability, risk_breakdown = model.predict(features)
        
        # Calculate confidence
        confidence = fraud_detector.calculate_confidence_score(fraud_probability)
        
        # Determine recommendation
        if fraud_probability > 0.7:
            recommendation = 'DENY'
            risk_level = 'HIGH'
        elif fraud_probability > 0.4:
            recommendation = 'MANUAL_REVIEW'
            risk_level = 'MEDIUM'
        else:
            recommendation = 'APPROVE'
            risk_level = 'LOW'
        
        return jsonify({
            'fraud_probability': float(fraud_probability),
            'fraud_percentage': float(fraud_probability * 100),
            'risk_level': risk_level,
            'recommendation': recommendation,
            'confidence': float(confidence),
            'card_type': card_type,
            'masked_card': card_validator.mask_card_number(card_number),
            'merchant': merchant,
            'amount': amount,
            'risk_breakdown': {k: float(v) for k, v in risk_breakdown.items()},
            'features': {k: float(v) for k, v in features.items()},
            'timestamp': datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        logger.error(f"Fraud detection error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze-pattern', methods=['POST'])
def analyze_pattern():
    """Analyze transaction patterns"""
    try:
        data = request.json
        
        transactions = data.get('transactions', [])
        
        if not transactions:
            return jsonify({'error': 'No transactions provided'}), 400
        
        # Calculate statistics
        amounts = [t.get('amount', 0) for t in transactions]
        
        analysis = {
            'total_transactions': len(transactions),
            'total_amount': sum(amounts),
            'average_amount': np.mean(amounts) if amounts else 0,
            'std_dev': float(np.std(amounts)) if amounts else 0,
            'min_amount': float(min(amounts)) if amounts else 0,
            'max_amount': float(max(amounts)) if amounts else 0,
            'merchants': list(set([t.get('merchant', 'UNKNOWN') for t in transactions])),
            'categories': list(set([t.get('category', 'UNKNOWN') for t in transactions])),
            'fraud_risk': 'LOW' if len(transactions) < 5 else 'MEDIUM' if len(transactions) < 10 else 'HIGH'
        }
        
        return jsonify(analysis), 200
    
    except Exception as e:
        logger.error(f"Pattern analysis error: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=False, port=5001, host='127.0.0.1')
