"""Seed script for CRM API.

Usage:
    # Ensure DATABASE_URL is set (e.g. to postgres) and Alembic migrations applied
    python scripts/seed.py

This will insert a few example customers using the app's CRUD layer.
"""
import os
import sys

# allow imports from repo root
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import crud, schemas


def main():
    # Ensure migrations have been applied before running this script.
    # Run: alembic upgrade head

    samples = [
        {
            'first_name': 'Ola',
            'last_name': 'Nordmann',
            'email': 'ola.nordmann@example.no',
            'phone': '91234567',
            'company': 'Example AS'
        },
        {
            'first_name': 'Kari',
            'last_name': 'Nordmann',
            'email': 'kari.nordmann@example.no',
            'phone': '+4791234567',
            'company': 'Example AS'
        }
    ]

    created = 0
    for s in samples:
        try:
            dto = schemas.CustomerCreateDTO(**s)
            crud.create_customer(dto)
            created += 1
        except Exception as e:
            print('Failed to create sample', s.get('email'), 'error:', e)

    print(f'Created {created} sample customers')


if __name__ == '__main__':
    main()
