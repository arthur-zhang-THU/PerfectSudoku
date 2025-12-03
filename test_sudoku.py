import unittest
from 数独 import SudokuBoard 

class TestSudokuLogic(unittest.TestCase):
    
    def setUp(self):
        """每个测试开始前都会运行，创建一个新的棋盘"""
        self.logic = SudokuBoard()

    def test_initial_state(self):
        """测试初始状态：应该是全 0 的空盘"""
        # 边界测试：空盘
        self.logic.clear()
        for r in range(9):
            for c in range(9):
                self.assertEqual(self.logic.get_value(r, c), 0)

    def test_check_valid_move(self):
        """测试规则检查：行、列、宫"""
        # 手动设置一个简单的场景
        # 第一行填入 1
        self.logic.board[0][0] = 1
        
        # 测试：同行再填 1 -> 应该 False
        self.assertFalse(self.logic.check_valid(0, 5, 1, self.logic.board))
        
        # 测试：同列再填 1 -> 应该 False
        self.assertFalse(self.logic.check_valid(5, 0, 1, self.logic.board))
        
        # 测试：同宫再填 1 (比如在 (1,1)) -> 应该 False
        self.assertFalse(self.logic.check_valid(1, 1, 1, self.logic.board))
        
        # 测试：合法位置填 2 -> 应该 True
        self.assertTrue(self.logic.check_valid(0, 1, 2, self.logic.board))

    def test_solver_capability(self):
        """测试求解器：能否解开一个空盘"""
        self.logic.clear()
        # 尝试填充整个板子
        result = self.logic._fill_board_backtrack()
        self.assertTrue(result, "求解器应该能成功填充空盘")
        
        # 验证填完后没有 0
        has_zero = any(0 in row for row in self.logic.board)
        self.assertFalse(has_zero, "填完的盘面不应包含 0")

    def test_uniqueness_generator(self):
        """
        这个测试非常重要，因为数独谜题的核心要求之一是“唯一解”
        """
        # 生成一个简单难度的题目（保留数字多，生成快）
        self.logic.generate(clue_count=50)
        
        # 此时 board 是题目（有空格），solution 是答案
        
        # 我们复制一份题目，尝试计算它的解的数量
        test_board = [row[:] for row in self.logic.board]
        
        # 使用 limit=2，看看能不能找到多于 1 个解
        # 注意：你需要确保 SudokuBoard 类里有 _count_solutions_backtrack 方法
        solution_count = self.logic._count_solutions_backtrack(test_board, limit=2)
        
        self.assertEqual(solution_count, 1, "生成的谜题必须有且仅有 1 个解")

    def test_boundary_inputs(self):
        """边界测试：输入非法数字"""
        # 这里我们主要测试 check_valid 对边界的处理    
        # 假设 board 为空
        self.logic.clear()
        
        # 正常数字 9
        self.assertTrue(self.logic.check_valid(0, 0, 9, self.logic.board))
        

if __name__ == '__main__':
    unittest.main()