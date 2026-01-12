#!/usr/bin/env python
"""
批量测试所有包是否可用
"""
import sys
import importlib

# 要测试的包列表
PACKAGES_TO_TEST = [
    "annotated_doc",
    "annotated_types",
    "anyio",
    "click",
    "colorama",
    "fastapi",
    "filelock",
    "fsspec",
    "geographiclib",
    "geopy",
    "h11",
    "idna",
    "jinja2",
    "joblib",
    "markupsafe",
    "mpmath",
    "networkx",
    "numpy",
    "pandas",
    "pydantic",
    "pydantic_core",
    "dateutil",
    "pytz",
    "redis",
    "sklearn",
    "scipy",
    "setuptools",
    "six",
    "starlette",
    "sympy",
    "threadpoolctl",
    "torch",
    "typing_extensions",
    "typing_inspection",
    "tzdata",
    "uvicorn"
]

# 特殊映射：PyPI名称 vs 导入名称
SPECIAL_MAPPING = {
    "python-dateutil": "dateutil",
    "scikit-learn": "sklearn",
    "typing-extensions": "typing_extensions",
    "typing-inspection": "typing_inspection",
}


def test_import(package_name):
    """测试单个包导入"""
    # 获取实际导入名称
    import_name = SPECIAL_MAPPING.get(package_name, package_name.replace("-", "_"))

    try:
        module = importlib.import_module(import_name)

        # 尝试获取版本信息
        version = getattr(module, "__version__", None)
        if version:
            return True, f"{version}"
        else:
            return True, "无版本信息"

    except ImportError as e:
        return False, str(e)
    except Exception as e:
        return False, f"其他错误: {e}"


def main():
    print("=" * 60)
    print("开始测试包导入...")
    print("=" * 60)

    results = []
    success_count = 0
    fail_count = 0

    for package in PACKAGES_TO_TEST:
        success, message = test_import(package)
        status = "✅" if success else "❌"
        results.append((package, status, message))

        if success:
            success_count += 1
        else:
            fail_count += 1

    # 打印结果
    print(f"\n测试完成: {success_count} 成功, {fail_count} 失败\n")

    # 详细结果
    max_name_len = max(len(pkg) for pkg, _, _ in results)

    print("详细结果:")
    print("-" * (max_name_len + 40))
    for package, status, message in results:
        if status == "✅":
            print(f"{status} {package:{max_name_len}} - 版本: {message}")
        else:
            print(f"{status} {package:{max_name_len}} - 错误: {message}")
    print("-" * (max_name_len + 40))

    # 总结
    print(f"\n📊 总结:")
    print(f"  成功: {success_count}/{len(PACKAGES_TO_TEST)}")
    print(f"  失败: {fail_count}/{len(PACKAGES_TO_TEST)}")

    if fail_count > 0:
        print(f"\n❌ 失败的包:")
        for package, status, message in results:
            if status == "❌":
                print(f"  - {package}: {message}")

    return fail_count == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)