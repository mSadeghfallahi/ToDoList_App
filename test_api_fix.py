#!/usr/bin/env python3
"""
Test script to verify the API fix for ProjectRead validation error.
Run this after starting the API server.
"""
import requests
import json
import sys

BASE_URL = "http://localhost:8000/api/v1"

def test_create_project():
    """Test creating a project"""
    print("\n=== Test 1: Create a Project ===")
    payload = {
        "name": "Test Project",
        "description": "A test project for the API"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/projects", json=payload)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 201:
            data = response.json()
            print("✓ Project created successfully!")
            print(json.dumps(data, indent=2))
            return data['id']
        else:
            print(f"✗ Error: {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print(f"✗ Connection error: {e}")
        return None

def test_get_project(project_id):
    """Test getting a project"""
    print(f"\n=== Test 2: Get Project {project_id} ===")
    
    try:
        response = requests.get(f"{BASE_URL}/projects/{project_id}")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✓ Project retrieved successfully!")
            print(json.dumps(data, indent=2))
            
            # Verify task_count exists and is a number
            if 'task_count' in data and isinstance(data['task_count'], int):
                print(f"✓ task_count field present and valid: {data['task_count']}")
            else:
                print("✗ task_count field missing or invalid")
        else:
            print(f"✗ Error: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"✗ Connection error: {e}")

def test_list_projects():
    """Test listing projects"""
    print("\n=== Test 3: List All Projects ===")
    
    try:
        response = requests.get(f"{BASE_URL}/projects")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Retrieved {len(data)} projects")
            if data:
                print("First project:")
                print(json.dumps(data[0], indent=2))
                
                # Verify task_count in list response
                if 'task_count' in data[0] and isinstance(data[0]['task_count'], int):
                    print(f"✓ task_count field present and valid in list response")
        else:
            print(f"✗ Error: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"✗ Connection error: {e}")

def test_create_task(project_id):
    """Test creating a task in the project"""
    print(f"\n=== Test 4: Create Task in Project {project_id} ===")
    payload = {
        "title": "Test Task",
        "description": "A test task",
        "due_date": "2025-02-15T17:00:00",
        "done": False
    }
    
    try:
        response = requests.post(f"{BASE_URL}/projects/{project_id}/tasks", json=payload)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 201:
            data = response.json()
            print("✓ Task created successfully!")
            print(json.dumps(data, indent=2))
            return data['id']
        else:
            print(f"✗ Error: {response.status_code}")
            print(response.text)
            return None
    except Exception as e:
        print(f"✗ Connection error: {e}")
        return None

def test_get_project_after_task(project_id):
    """Test getting project after adding a task (task_count should be 1)"""
    print(f"\n=== Test 5: Get Project {project_id} After Adding Task ===")
    
    try:
        response = requests.get(f"{BASE_URL}/projects/{project_id}")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✓ Project retrieved successfully!")
            print(json.dumps(data, indent=2))
            
            # Verify task_count is now 1
            if data.get('task_count') == 1:
                print(f"✓ task_count correctly updated to 1")
            else:
                print(f"✗ task_count is {data.get('task_count')}, expected 1")
        else:
            print(f"✗ Error: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"✗ Connection error: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("API Fix Verification Tests")
    print("=" * 60)
    
    # Test creating a project
    project_id = test_create_project()
    
    if project_id:
        # Test getting the project
        test_get_project(project_id)
        
        # Test listing projects
        test_list_projects()
        
        # Test creating a task
        task_id = test_create_task(project_id)
        
        # Test getting project after adding task
        test_get_project_after_task(project_id)
        
        print("\n" + "=" * 60)
        print("✓ All tests completed!")
        print("=" * 60)
    else:
        print("\n✗ Failed to create project. Please ensure the API server is running.")
        sys.exit(1)
