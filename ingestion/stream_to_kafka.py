#!/usr/bin/env python3
"""
OPTIONAL: Stream data to Kafka for real-time ingestion demo.
This is an advanced example and requires Kafka to be running.

To use:
1. Start Kafka: docker compose -f ops/docker-compose.kafka.yml up -d
2. Install kafka-python: pip install kafka-python
3. Run this script: python ingestion/stream_to_kafka.py
"""

import json
import time
from datetime import datetime
from faker import Faker

try:
    from kafka import KafkaProducer
except ImportError:
    print("ERROR: kafka-python not installed. Install with: pip install kafka-python")
    print("This script is optional and requires Kafka to be running.")
    exit(1)

fake = Faker()
Faker.seed(42)

def create_producer():
    """Create Kafka producer."""
    return KafkaProducer(
        bootstrap_servers=['localhost:9092'],
        value_serializer=lambda v: json.dumps(v).encode('utf-8')
    )

def generate_order_event():
    """Generate a synthetic order event."""
    return {
        "order_id": fake.uuid4(),
        "user_id": fake.random_int(min=1, max=1000),
        "amount": round(fake.pyfloat(min_value=10, max_value=1000), 2),
        "currency": fake.random_element(elements=("USD", "EUR", "GBP")),
        "status": fake.random_element(elements=("created", "paid", "shipped")),
        "ordered_at": datetime.now().isoformat()
    }

def main():
    print("Starting Kafka producer...")
    print("Make sure Kafka is running: docker compose -f ops/docker-compose.kafka.yml up -d")
    
    try:
        producer = create_producer()
        topic = "orders"
        
        print(f"Producing events to topic '{topic}'...")
        print("Press Ctrl+C to stop")
        
        event_count = 0
        while True:
            event = generate_order_event()
            producer.send(topic, value=event)
            event_count += 1
            
            if event_count % 10 == 0:
                print(f"Sent {event_count} events...")
            
            time.sleep(1)  # Send one event per second
            
    except KeyboardInterrupt:
        print(f"\nStopped. Sent {event_count} events total.")
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure Kafka is running and accessible at localhost:9092")

if __name__ == "__main__":
    main()




