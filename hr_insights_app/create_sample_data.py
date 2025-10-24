#!/usr/bin/env python3
"""
Create sample data for the HR Insights app using SQLite.
This script creates the database schema and populates it with sample data.
"""

import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def create_tables():
    """Create the database tables"""
    conn = sqlite3.connect('hr_insights.db')
    cursor = conn.cursor()
    
    # Create tables with SQLite-compatible syntax
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            review_id TEXT PRIMARY KEY,
            employee_id TEXT,
            respondent_group TEXT,
            review_date DATE,
            review_cycle TEXT,
            score_overall DECIMAL(4,2),
            score_technical DECIMAL(4,2),
            score_leadership DECIMAL(4,2),
            free_text TEXT,
            source_system TEXT,
            pii_redacted INTEGER DEFAULT 1
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS survey_responses (
            response_id TEXT PRIMARY KEY,
            employee_id TEXT,
            respondent_group TEXT,
            survey_name TEXT,
            question_id TEXT,
            question_text TEXT,
            answer_text TEXT,
            answer_numeric DECIMAL(6,3),
            submitted_at DATETIME,
            source_system TEXT,
            pii_redacted INTEGER DEFAULT 1
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transcript_chunks (
            chunk_id TEXT PRIMARY KEY,
            meeting_id TEXT,
            employee_id TEXT,
            respondent_group TEXT,
            start_time_s INTEGER DEFAULT 0,
            end_time_s INTEGER DEFAULT 0,
            text TEXT,
            language TEXT,
            sentiment_score DECIMAL(6,4),
            key_phrases TEXT,
            adjectives_json TEXT,
            pii_redacted INTEGER DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS adjective_counts (
            bucket_date DATE,
            respondent_group TEXT,
            adjective TEXT,
            count INTEGER,
            PRIMARY KEY (bucket_date, respondent_group, adjective)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS score_timeseries (
            bucket_date DATE,
            respondent_group TEXT,
            metric TEXT,
            value DECIMAL(6,3),
            PRIMARY KEY (bucket_date, respondent_group, metric)
        )
    ''')
    
    conn.commit()
    conn.close()

def generate_sample_data():
    """Generate diverse sample data for all tables with lots of negative reviews"""
    conn = sqlite3.connect('hr_insights.db')
    
    # Sample data parameters
    employee_ids = [f"EMP{i:03d}" for i in range(1, 51)]  # More employees
    respondent_groups = ["teammates", "other_employees", "clients"]
    adjectives = ["collaborative", "innovative", "reliable", "creative", "analytical", 
                 "supportive", "proactive", "detail-oriented", "communicative", "leadership",
                 "unreliable", "disorganized", "unprofessional", "difficult", "incompetent",
                 "lazy", "arrogant", "uncooperative", "inefficient", "problematic"]
    
    # Generate diverse reviews data with more negative reviews
    reviews_data = []
    review_templates = {
        'positive': [
            "Outstanding performance this quarter. Consistently exceeds expectations and brings innovative solutions to complex problems.",
            "Excellent team player with strong leadership qualities. Always willing to help colleagues and takes initiative on challenging projects.",
            "Highly skilled and reliable team member. Delivers high-quality work on time and contributes significantly to team success.",
            "Exceptional technical expertise combined with great communication skills. A true asset to the organization.",
            "Consistently demonstrates strong work ethic and positive attitude. Goes above and beyond to ensure project success."
        ],
        'negative': [
            "Significant performance issues this quarter. Consistently misses deadlines and requires constant supervision.",
            "Poor communication skills and unwilling to collaborate with team members. Creates tension in the workplace.",
            "Quality of work is below expectations. Multiple errors and rework required on most deliverables.",
            "Unprofessional behavior and negative attitude affecting team morale. Needs immediate improvement.",
            "Lacks initiative and requires constant direction. Not meeting basic job requirements.",
            "Frequent absences and unreliable attendance. Performance has declined significantly over the past months.",
            "Difficult to work with and resistant to feedback. Creates unnecessary conflicts with colleagues.",
            "Incompetent handling of assigned tasks. Multiple complaints from clients and team members.",
            "Arrogant attitude and unwilling to learn from mistakes. Toxic influence on team dynamics.",
            "Consistently underperforming despite multiple coaching sessions. Not suitable for current role."
        ],
        'neutral': [
            "Meets basic job requirements. Performance is adequate but has room for improvement.",
            "Standard performance with occasional good contributions. Generally reliable team member.",
            "Work quality is acceptable but lacks initiative. Completes assigned tasks without exceeding expectations.",
            "Average performance across all metrics. No major issues but also no exceptional contributions.",
            "Satisfactory work output with some areas for development. Generally cooperative team member."
        ]
    }
    
    # Weight the distribution: 30% positive, 50% negative, 20% neutral
    review_types = ['positive'] * 30 + ['negative'] * 50 + ['neutral'] * 20
    
    for i in range(200):  # More reviews
        review_type = random.choice(review_types)
        template = random.choice(review_templates[review_type])
        
        # Generate scores based on review type
        if review_type == 'positive':
            score_overall = round(random.uniform(4.0, 5.0), 2)
            score_technical = round(random.uniform(4.0, 5.0), 2)
            score_leadership = round(random.uniform(4.0, 5.0), 2)
        elif review_type == 'negative':
            score_overall = round(random.uniform(1.0, 2.5), 2)
            score_technical = round(random.uniform(1.0, 2.5), 2)
            score_leadership = round(random.uniform(1.0, 2.5), 2)
        else:  # neutral
            score_overall = round(random.uniform(2.5, 3.5), 2)
            score_technical = round(random.uniform(2.5, 3.5), 2)
            score_leadership = round(random.uniform(2.5, 3.5), 2)
        
        reviews_data.append({
            'review_id': f"REV{i:04d}",
            'employee_id': random.choice(employee_ids),
            'respondent_group': random.choice(respondent_groups),
            'review_date': (datetime.now() - timedelta(days=random.randint(1, 365))).strftime('%Y-%m-%d'),
            'review_cycle': random.choice(['Q1', 'Q2', 'Q3', 'Q4']),
            'score_overall': score_overall,
            'score_technical': score_technical,
            'score_leadership': score_leadership,
            'free_text': template,
            'source_system': 'sample_system',
            'pii_redacted': 1
        })
    
    # Generate diverse transcript_chunks data
    transcript_data = []
    positive_texts = [
        "Excellent work on the project! Really impressed with the quality and attention to detail.",
        "Outstanding collaboration and communication throughout the process. Great team player.",
        "Exceptional leadership and initiative shown in this initiative. A true asset to the team.",
        "Very professional and reliable team member. Consistently delivers high-quality work.",
        "Creative solution to a complex problem. Shows great analytical thinking and innovation.",
        "Amazing dedication and work ethic. Goes above and beyond expectations consistently.",
        "Outstanding technical skills and problem-solving abilities. Very impressed with the results.",
        "Great communication skills and positive attitude. Makes working together a pleasure.",
        "Excellent project management and organizational skills. Keeps everything on track.",
        "Outstanding customer service and client relations. Always receives positive feedback."
    ]
    negative_texts = [
        "There were significant issues with meeting deadlines and communication throughout the project.",
        "The approach was completely disorganized and lacked any systematic planning or structure.",
        "Serious concerns about the quality of deliverables. Multiple errors and rework required.",
        "Poor collaboration and team dynamics. Creates unnecessary tension and conflicts.",
        "The project faced numerous avoidable challenges due to lack of preparation and foresight.",
        "Unprofessional behavior and negative attitude affecting the entire team's morale.",
        "Incompetent handling of basic tasks. Requires constant supervision and correction.",
        "Arrogant attitude and unwilling to accept feedback or learn from mistakes.",
        "Frequent absences and unreliable attendance. Performance has declined significantly.",
        "Toxic influence on team dynamics. Multiple complaints from colleagues and clients.",
        "Consistently underperforming despite multiple coaching sessions and support.",
        "Difficult to work with and resistant to any form of constructive criticism.",
        "Lacks basic skills required for the role. Not suitable for current responsibilities.",
        "Creates unnecessary drama and conflicts. Negative impact on team productivity.",
        "Unreliable and unprofessional. Not meeting minimum job requirements."
    ]
    neutral_texts = [
        "The project was completed according to specifications without any major issues.",
        "Standard performance with some areas showing potential for improvement.",
        "Met the basic requirements of the assignment within the given timeframe.",
        "Adequate work quality with room for growth and development.",
        "No major problems but also no exceptional performance or standout contributions.",
        "Generally reliable team member who completes assigned tasks satisfactorily.",
        "Average performance across most metrics with occasional good contributions.",
        "Work output is acceptable but lacks initiative and proactive thinking.",
        "Satisfactory completion of duties without exceeding expectations.",
        "Cooperative team member who follows instructions and meets basic standards."
    ]
    
    # Weight the distribution: 25% positive, 60% negative, 15% neutral
    all_texts = positive_texts + negative_texts + neutral_texts
    text_weights = [0.25/len(positive_texts)] * len(positive_texts) + \
                   [0.60/len(negative_texts)] * len(negative_texts) + \
                   [0.15/len(neutral_texts)] * len(neutral_texts)
    
    for i in range(500):  # More transcript chunks
        text = random.choices(all_texts, weights=text_weights)[0]
        
        # Assign sentiment based on text type
        if text in positive_texts:
            sentiment = round(random.uniform(0.4, 1.0), 4)
        elif text in negative_texts:
            sentiment = round(random.uniform(-1.0, -0.4), 4)
        else:
            sentiment = round(random.uniform(-0.3, 0.3), 4)
            
        transcript_data.append({
            'chunk_id': f"CHUNK{i:04d}",
            'meeting_id': f"MEET{random.randint(1, 100):03d}",
            'employee_id': random.choice(employee_ids),
            'respondent_group': random.choice(respondent_groups),
            'start_time_s': random.randint(0, 3600),
            'end_time_s': random.randint(0, 3600) + 30,
            'text': text,
            'language': 'en',
            'sentiment_score': sentiment,
            'key_phrases': 'sample phrases',
            'adjectives_json': '{"collaborative": 1, "reliable": 1}',
            'pii_redacted': 1,
            'created_at': (datetime.now() - timedelta(days=random.randint(1, 90))).strftime('%Y-%m-%d %H:%M:%S')
        })
    
    # Generate more realistic score_timeseries data with more variation
    score_data = []
    metrics = ['overall', 'technical', 'leadership', 'sentiment']
    
    for date_offset in range(120):  # Last 120 days
        date = (datetime.now() - timedelta(days=date_offset)).strftime('%Y-%m-%d')
        for group in respondent_groups:
            for metric in metrics:
                # Generate more realistic and varied trends
                if metric == 'sentiment':
                    base_value = random.uniform(-0.5, 0.3)  # More negative sentiment
                elif metric == 'overall':
                    base_value = random.uniform(2.5, 4.2)  # Lower overall scores
                elif metric == 'technical':
                    base_value = random.uniform(2.8, 4.5)  # Technical skills vary more
                elif metric == 'leadership':
                    base_value = random.uniform(2.0, 4.0)  # Leadership scores lower
                
                # Add more dramatic trends and noise
                trend = np.sin(date_offset / 20) * random.uniform(0.5, 1.0)  # More dramatic cycles
                noise = random.uniform(-0.5, 0.5)  # More noise
                value = base_value + trend + noise
                
                # Ensure values stay within reasonable bounds
                if metric == 'sentiment':
                    value = max(-1.0, min(1.0, value))
                else:
                    value = max(1.0, min(5.0, value))
                
                score_data.append({
                    'bucket_date': date,
                    'respondent_group': group,
                    'metric': metric,
                    'value': round(value, 3)
                })
    
    # Generate more diverse adjective_counts data
    adjective_data = []
    for date_offset in range(60):  # Last 60 days
        date = (datetime.now() - timedelta(days=date_offset)).strftime('%Y-%m-%d')
        for group in respondent_groups:
            for adj in adjectives:
                # More variation in counts, with negative adjectives having higher counts
                if adj in ["unreliable", "disorganized", "unprofessional", "difficult", "incompetent",
                          "lazy", "arrogant", "uncooperative", "inefficient", "problematic"]:
                    count = random.randint(0, 50)  # Higher counts for negative adjectives
                else:
                    count = random.randint(0, 30)  # Lower counts for positive adjectives
                
                if count > 0:
                    adjective_data.append({
                        'bucket_date': date,
                        'respondent_group': group,
                        'adjective': adj,
                        'count': count
                    })
    
    # Insert data into tables
    df_reviews = pd.DataFrame(reviews_data)
    df_reviews.to_sql('reviews', conn, if_exists='replace', index=False)
    
    df_transcripts = pd.DataFrame(transcript_data)
    df_transcripts.to_sql('transcript_chunks', conn, if_exists='replace', index=False)
    
    df_scores = pd.DataFrame(score_data)
    df_scores.to_sql('score_timeseries', conn, if_exists='replace', index=False)
    
    df_adjectives = pd.DataFrame(adjective_data)
    df_adjectives.to_sql('adjective_counts', conn, if_exists='replace', index=False)
    
    conn.commit()
    conn.close()
    
    print("Diverse sample data generated successfully!")
    print(f"- {len(reviews_data)} reviews (50% negative, 30% positive, 20% neutral)")
    print(f"- {len(transcript_data)} transcript chunks (60% negative, 25% positive, 15% neutral)")
    print(f"- {len(score_data)} score time series entries")
    print(f"- {len(adjective_data)} adjective count entries")
    print("\nData includes:")
    print("- More realistic negative reviews and feedback")
    print("- Varied sentiment scores with more negative sentiment")
    print("- Lower overall performance scores")
    print("- More diverse adjective usage including negative terms")

if __name__ == "__main__":
    print("Creating HR Insights sample database...")
    create_tables()
    generate_sample_data()
    print("Database created at: hr_insights.db")
