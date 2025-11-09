from werkzeug.datastructures import FileStorage

'''
返回状态包装类, 用于封装返回信息。
state: 状态码, True表示成功, False表示失败
state_desc: 状态描述, 用于描述状态码的含义, 可以作为错误信息使用
创建这个类的目的在于下面两点:
    1. 可以复用错误信息
    2. 当判断到返回状态为True时, 可以直接返回结果, 而不用再获取信息。如果不使用这个类, 返回只有一个信息, 不便于判断是否成功。
注: 第一次尝试这个(>v<)
'''
class ReturnState:
    def __init__(self, state: bool, state_desc: str):
        self.state = state
        self.state_desc = state_desc
    
    def get_payload(self):
        return self.state_desc;
    
    def get_state(self):
        return self.state;


'''
用于文件的返回状态包装类
'''
class FileReturnState(ReturnState):
    def __init__(self, state: bool, state_desc: str, state_file: FileStorage | None):
        super().__init__(state, state_desc);
        self.file = state_file;

    def get_file(self):
        return self.file;