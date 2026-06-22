import sys

from app.import_process.agent.main_graph import kb_import_app
from app.import_process.agent.state import ImportGraphState


def test_pdf_flow():
    print("\n==测试PDF文件处理流程==")
    # 模拟初始化状态
    initial_state = ImportGraphState(
        task_id="test_task_001",
        local_file_path="test.pdf",
        local_dir="./output",
        # 确保相关开关被正确初始化（根据您的 state 定义，有些可能是默认值）
        is_pdf_read_enabled=True
    )

    # 运行图
    print("开始运行....")
    try:
        # 修正点：使用 .invoke() 方法
        result = kb_import_app.invoke(initial_state)
        print("运行结束，最终的状态 keys:", result.keys())
    except Exception as e:
        print(f"运行报错：{e}")
        # 打印详细堆栈以便调试
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("----", sys.path)
    test_pdf_flow()