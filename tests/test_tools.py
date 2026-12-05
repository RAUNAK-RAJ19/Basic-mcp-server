from nexus_mcp.tools.filesystem import register_filesystem_tools


class FakeMCP:
    def __init__(self):
        self.tools = {}

    def tool(self):
        def decorator(fn):
            self.tools[fn.__name__] = fn
            return fn
        return decorator


def test_filesystem_tools_register():
    fake = FakeMCP()
    register_filesystem_tools(fake)
    assert "workspace_list" in fake.tools
    assert "workspace_read_file" in fake.tools
    assert "workspace_write_file" in fake.tools
    assert "workspace_search" in fake.tools
