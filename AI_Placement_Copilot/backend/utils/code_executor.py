import subprocess
import sys
import os
import tempfile
import time
import json
import re
from typing import List, Dict, Any

def execute_code(language: str, code: str, test_cases: List[Dict[str, Any]], method_name: str = "solution", timeout: int = 5) -> Dict[str, Any]:
    """Main entry point for executing code in different languages using class Solution architecture."""
    language = language.lower()
    if language == "python":
        return execute_python_code(code, test_cases, method_name, timeout)
    elif language == "javascript":
        return execute_js_code(code, test_cases, method_name, timeout)
    elif language == "cpp":
        return execute_cpp_code(code, test_cases, method_name, timeout)
    elif language == "java":
        return execute_java_code(code, test_cases, method_name, timeout)
    else:
        return {"error": f"Language '{language}' is not supported."}

def execute_python_code(code: str, test_cases: List[Dict[str, Any]], method_name: str, timeout: int = 5) -> Dict[str, Any]:
    results = []
    
    for i, test in enumerate(test_cases):
        input_val = test.get("input")
        expected = test.get("expected")
        json_str = json.dumps(input_val).replace("'''", "\\'\\'\\'")

        full_code = f"""
import json, collections, math, heapq, bisect, inspect
{code}

try:
    input_str = r'''{json_str}'''
    input_obj = json.loads(input_str)
    
    obj = Solution()
    method = getattr(obj, '{method_name}', None)
    if not method:
        print("ERROR: Method {method_name} not found in class Solution")
        sys.exit(1)
        
    sig = inspect.signature(method)
    num_params = len(sig.parameters)
    
    if isinstance(input_obj, dict):
        result = method(**input_obj)
    elif isinstance(input_obj, list):
        if num_params == 1:
            result = method(input_obj)
        else:
            result = method(*input_obj)
    else:
        result = method(input_obj)
        
    print(json.dumps(result))
except Exception as e:
    print(f"ERROR: {{str(e)}}")
"""
        with tempfile.NamedTemporaryFile(suffix=".py", delete=False, mode='w', encoding='utf-8') as tmp:
            tmp.write(full_code)
            tmp_path = tmp.name
        
        try:
            start_time = time.time()
            process = subprocess.run([sys.executable, tmp_path], capture_output=True, text=True, timeout=timeout)
            results.append(parse_process_output(process, expected, time.time() - start_time, i+1))
        except subprocess.TimeoutExpired:
            results.append({"test_case": i + 1, "passed": False, "error": "Timeout", "time": timeout})
        finally:
            if os.path.exists(tmp_path): os.remove(tmp_path)
            
    return {"passed": all(r.get("passed", False) for r in results), "results": results}

def execute_js_code(code: str, test_cases: List[Dict[str, Any]], method_name: str, timeout: int = 5) -> Dict[str, Any]:
    results = []
    for i, test in enumerate(test_cases):
        input_val = test.get("input")
        expected = test.get("expected")
        args = list(input_val.values()) if isinstance(input_val, dict) else [input_val]
        
        full_code = f"""
{code}
const input = {json.dumps(args)};
try {{
    const obj = new Solution();
    if (typeof obj.{method_name} !== 'function') throw new Error("Method {method_name} not found in class Solution");
    const result = obj.{method_name}(...input);
    console.log(JSON.stringify(result));
}} catch (e) {{
    console.log("ERROR: " + e.message);
}}
"""
        with tempfile.NamedTemporaryFile(suffix=".js", delete=False, mode='w') as tmp:
            tmp.write(full_code)
            tmp_path = tmp.name
        
        try:
            start_time = time.time()
            process = subprocess.run(["node", tmp_path], capture_output=True, text=True, timeout=timeout)
            results.append(parse_process_output(process, expected, time.time() - start_time, i+1))
        except subprocess.TimeoutExpired:
            results.append({"test_case": i + 1, "passed": False, "error": "Timeout", "time": timeout})
        finally:
            if os.path.exists(tmp_path): os.remove(tmp_path)
    return {"passed": all(r["passed"] for r in results), "results": results}

def execute_cpp_code(code: str, test_cases: List[Dict[str, Any]], method_name: str, timeout: int = 5) -> Dict[str, Any]:
    results = []
    
    def to_cpp(val):
        if isinstance(val, list):
            if not val: return "{}"
            if isinstance(val[0], str): return "vector<string>{" + ", ".join(f'"{v}"' for v in val) + "}"
            if isinstance(val[0], list): return "vector<vector<int>>{" + ", ".join(to_cpp(v) for v in val) + "}"
            return "vector<int>{" + ", ".join(str(v) for v in val) + "}"
        if isinstance(val, str): return f'"{val}"'
        if isinstance(val, bool): return "true" if val else "false"
        return str(val)

    for i, test in enumerate(test_cases):
        input_val = test.get("input")
        expected = test.get("expected")
        args = list(input_val.values()) if isinstance(input_val, dict) else [input_val]
        cpp_args = [to_cpp(v) for v in args]
        
        full_code = f"""
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <map>
#include <set>
using namespace std;

{code}

void print_res(int v) {{ cout << v << endl; }}
void print_res(bool v) {{ cout << (v ? "true" : "false") << endl; }}
void print_res(const string& v) {{ cout << "\\"" << v << "\\"" << endl; }}
void print_res(const vector<int>& v) {{
    cout << "[";
    for(size_t i=0; i<v.size(); ++i) cout << v[i] << (i==v.size()-1 ? "" : ", ");
    cout << "]" << endl;
}}

int main() {{
    try {{
        Solution obj;
        auto res = obj.{method_name}({", ".join(cpp_args)});
        print_res(res);
    }} catch(const exception& e) {{
        cout << "ERROR: " << e.what() << endl;
    }}
    return 0;
}}
"""
        with tempfile.NamedTemporaryFile(suffix=".cpp", delete=False, mode='w') as tmp:
            tmp.write(full_code)
            src_path = tmp.name
        
        exe_path = src_path.replace(".cpp", ".exe")
        try:
            # Compile
            compile_proc = subprocess.run(["g++", src_path, "-o", exe_path], capture_output=True, text=True)
            if compile_proc.returncode != 0:
                results.append({"test_case": i + 1, "passed": False, "error": "Compilation Error:\\n" + compile_proc.stderr, "time": 0.0})
                continue
            
            # Run
            start_time = time.time()
            process = subprocess.run([exe_path], capture_output=True, text=True, timeout=timeout)
            results.append(parse_process_output(process, expected, time.time() - start_time, i+1))
        except FileNotFoundError:
            results.append({"test_case": i + 1, "passed": False, "error": "C++ compiler (g++) not found on system path.", "time": 0.0})
        except subprocess.TimeoutExpired:
            results.append({"test_case": i + 1, "passed": False, "error": "Timeout", "time": timeout})
        finally:
            for p in [src_path, exe_path]:
                if os.path.exists(p): os.remove(p)
                
    return {"passed": all(r.get("passed", False) for r in results), "results": results}

def execute_java_code(code: str, test_cases: List[Dict[str, Any]], method_name: str, timeout: int = 5) -> Dict[str, Any]:
    results = []
    
    # Strip public from 'public class Solution' to allow compiling in Main.java
    code = re.sub(r'public\s+class\s+Solution', 'class Solution', code)
    
    def to_java(val):
        if isinstance(val, list):
            if not val: return "new int[]{}"
            if isinstance(val[0], str): return "new String[]{" + ", ".join(f'"{v}"' for v in val) + "}"
            if isinstance(val[0], list): return "new int[][]{" + ", ".join(to_java(v) for v in val) + "}"
            return "new int[]{" + ", ".join(str(v) for v in val) + "}"
        if isinstance(val, str): return f'"{val}"'
        if isinstance(val, bool): return "true" if val else "false"
        return str(val)

    for i, test in enumerate(test_cases):
        input_val = test.get("input")
        expected = test.get("expected")
        args = list(input_val.values()) if isinstance(input_val, dict) else [input_val]
        java_args = [to_java(v) for v in args]
        
        full_code = f"""
import java.util.*;
import java.util.stream.*;

{code}

public class Main {{
    public static void main(String[] args) {{
        try {{
            Solution obj = new Solution();
            Object res = obj.{method_name}({", ".join(java_args)});
            if (res instanceof int[]) {{
                System.out.println(Arrays.toString((int[])res));
            }} else if (res instanceof boolean[]) {{
                System.out.println(Arrays.toString((boolean[])res));
            }} else if (res instanceof Object[]) {{
                System.out.println(Arrays.deepToString((Object[])res));
            }} else {{
                System.out.println(res);
            }}
        }} catch (Exception e) {{
            System.out.println("ERROR: " + e.getMessage());
        }}
    }}
}}
"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            src_path = os.path.join(tmp_dir, "Main.java")
            with open(src_path, "w") as f: f.write(full_code)
            
            try:
                # Compile
                compile_proc = subprocess.run(["javac", src_path], capture_output=True, text=True)
                if compile_proc.returncode != 0:
                    results.append({"test_case": i + 1, "passed": False, "error": "Compilation Error:\\n" + compile_proc.stderr, "time": 0.0})
                    continue
                
                # Run
                start_time = time.time()
                process = subprocess.run(["java", "-cp", tmp_dir, "Main"], capture_output=True, text=True, timeout=timeout)
                results.append(parse_process_output(process, expected, time.time() - start_time, i+1))
            except FileNotFoundError:
                results.append({"test_case": i + 1, "passed": False, "error": "Java compiler (javac) or runner (java) not found on system path.", "time": 0.0})
            except subprocess.TimeoutExpired:
                results.append({"test_case": i + 1, "passed": False, "error": "Timeout", "time": timeout})
            
    return {"passed": all(r.get("passed", False) for r in results), "results": results}

def parse_process_output(process, expected, elapsed, test_idx):
    output = process.stdout.strip()
    error = process.stderr.strip()
    
    if process.returncode != 0:
        return {"test_case": test_idx, "passed": False, "error": error or output or "System Error", "time": round(elapsed, 3)}
    if output.startswith("ERROR:"):
        return {"test_case": test_idx, "passed": False, "error": output, "time": round(elapsed, 3)}
    
    try:
        actual = json.loads(output)
        if actual == expected:
            return {"test_case": test_idx, "passed": True, "output": output, "time": round(elapsed, 3)}
        else:
            return {"test_case": test_idx, "passed": False, "output": output, "expected": str(expected), "time": round(elapsed, 3)}
    except:
        # Some outputs might just be raw strings
        if output == str(expected):
            return {"test_case": test_idx, "passed": True, "output": output, "time": round(elapsed, 3)}
        return {"test_case": test_idx, "passed": False, "error": "Output Parsing Error or Mismatch", "output": output, "time": round(elapsed, 3)}
