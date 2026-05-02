import requests
import json

SERVER_URL = "http://localhost:8000/api/dsa/run"
payload = {
    "code": """class Solution:
    def twoSum(self, nums, target):
        for i in range(len(nums)):
            for j in range(i+1, len(nums)):
                if nums[i] + nums[j] == target:
                    return [i, j]
        return []""",
    "language": "python",
    "title": "Two Sum",
    "thread_id": "test_123"
}

r = requests.post(SERVER_URL, json=payload)
print("PYTHON:", json.dumps(r.json(), indent=2))

payload["language"] = "javascript"
payload["code"] = """class Solution {
    twoSum(nums, target) {
        for(let i=0; i<nums.length; i++) {
            for(let j=i+1; j<nums.length; j++) {
                if(nums[i]+nums[j] === target) return [i, j];
            }
        }
        return [];
    }
}"""
r = requests.post(SERVER_URL, json=payload)
print("JS:", json.dumps(r.json(), indent=2))

payload["language"] = "java"
payload["code"] = """public class Solution {
    public int[] twoSum(int[] nums, int target) {
        for(int i=0; i<nums.length; i++) {
            for(int j=i+1; j<nums.length; j++) {
                if(nums[i] + nums[j] == target) return new int[]{i, j};
            }
        }
        return new int[]{};
    }
}"""
r = requests.post(SERVER_URL, json=payload)
print("JAVA:", json.dumps(r.json(), indent=2))

payload["language"] = "cpp"
payload["code"] = """class Solution {
public:
    vector<int> twoSum(vector<int>& nums, int target) {
        for(int i=0; i<nums.size(); i++) {
            for(int j=i+1; j<nums.size(); j++) {
                if(nums[i] + nums[j] == target) return {i, j};
            }
        }
        return {};
    }
};"""
r = requests.post(SERVER_URL, json=payload)
print("CPP:", json.dumps(r.json(), indent=2))
