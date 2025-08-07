import pytest
import requests

BASE_URL = "http://localhost:8080"

@pytest.fixture(scope="module")
def new_student():
    # 用于测试添加和删除
    return {"name": "pytest学生", "age": 23}

def test_get_all_students():
    resp = requests.get(f"{BASE_URL}/api/students")
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert isinstance(data["data"], list)

def test_add_student(new_student):
    resp = requests.post(f"{BASE_URL}/api/students", json=new_student)
    assert resp.status_code == 201
    data = resp.json()
    assert data["success"] is True
    assert "student_id" in data["data"]
    # 保存ID供后续测试
    new_student["student_id"] = data["data"]["student_id"]

def test_get_student_by_id(new_student):
    student_id = new_student.get("student_id")
    assert student_id is not None
    resp = requests.get(f"{BASE_URL}/api/students/{student_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert data["data"]["student_name"] == new_student["name"]

def test_update_student(new_student):
    student_id = new_student.get("student_id")
    update_data = {"name": "pytest学生更新", "age": 24}
    resp = requests.put(f"{BASE_URL}/api/students/{student_id}", json=update_data)
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True

def test_search_student():
    resp = requests.get(f"{BASE_URL}/api/students/search?keyword=pytest")
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True
    assert isinstance(data["data"], list)

def test_delete_student(new_student):
    student_id = new_student.get("student_id")
    resp = requests.delete(f"{BASE_URL}/api/students/{student_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["success"] is True

def test_get_nonexistent_student():
    resp = requests.get(f"{BASE_URL}/api/students/999999")
    assert resp.status_code == 404
    data = resp.json()
    assert data["success"] is False

def test_add_invalid_student():
    resp = requests.post(f"{BASE_URL}/api/students", json={"name": "", "age": 20})
    assert resp.status_code == 400
    data = resp.json()
    assert data["success"] is False