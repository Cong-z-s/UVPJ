import sys
import os

# 添加src到Python路径，这样可以直接导入
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.models.attention import SpatialAttention, TemporalAttention
import torch


def 测试环境():
    print("=== 时空推荐系统环境测试 ===")

    # 测试导入
    print("1. 测试导入自定义模块...")
    spatial_attn = SpatialAttention(d_model=64)
    temporal_attn = TemporalAttention(d_model=64)
    print("   ✓ 成功导入时空注意力模块")

    # 测试模型前向传播
    print("2. 测试模型前向传播...")
    test_input = torch.randn(2, 10, 64)  # [batch, seq_len, dim]

    spatial_output, spatial_weights = spatial_attn(test_input, test_input, test_input)
    print(f"   空间注意力输出形状: {spatial_output.shape}")

    temporal_output, temporal_weights = temporal_attn(test_input)
    print(f"   时间注意力输出形状: {temporal_output.shape}")

    print("3. 测试数据流...")
    print(f"   输入张量形状: {test_input.shape}")
    print(f"   空间注意力权重形状: {spatial_weights.shape}")
    print(f"   时间注意力权重形状: {temporal_weights.shape}")

    print("\n🎉 所有测试通过！可以开始开发时空推荐系统了。")

    return True


if __name__ == "__main__":
    测试环境()