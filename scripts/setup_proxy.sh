# 代理配置脚本
# 运行此脚本启用代理：source scripts/setup_proxy.sh

# 设置代理地址（根据你的 VPN 软件调整端口）
export HTTP_PROXY=http://127.0.0.1:7890
export HTTPS_PROXY=http://127.0.0.1:7890
export http_proxy=http://127.0.0.1:7890
export https_proxy=http://127.0.0.1:7890

# 验证代理
echo "✅ 代理已启用"
echo "HTTP_PROXY: $HTTP_PROXY"
echo "HTTPS_PROXY: $HTTPS_PROXY"

# 测试连接
echo ""
echo "测试 Google 连接..."
curl -s --connect-timeout 5 https://www.google.com > /dev/null && echo "✅ Google 可访问" || echo "❌ Google 不可访问"

echo ""
echo "代理配置完成！"
