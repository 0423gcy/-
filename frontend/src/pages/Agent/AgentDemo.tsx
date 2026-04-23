import { useState } from 'react'
import { Card, Form, Input, Button, Result, Tag, Space, Divider, Spin, message } from 'antd'
import { RobotOutlined, ThunderboltOutlined, TeamOutlined, QuestionCircleOutlined, ClockCircleOutlined, CheckCircleOutlined } from '@ant-design/icons'
import { agentApi } from '../../api'

const { TextArea } = Input

const AgentDemo = () => {
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [form] = Form.useForm()

  const handleAnalyze = async (values: any) => {
    setLoading(true)
    setResult(null)
    try {
      const response = await agentApi.analyze(values)
      setResult(response.data)
      message.success('分析完成！')
    } catch (error: any) {
      if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
        message.error('分析超时，请重试')
      } else if (error.response?.status === 500) {
        message.error('分析失败: ' + (error.response?.data?.detail || '服务器错误'))
      } else {
        message.error('分析失败，请检查后端服务是否运行')
      }
    } finally {
      setLoading(false)
    }
  }

  const priorityColors: Record<string, string> = {
    P0: '#ff4d4f',
    P1: '#fa8c16',
    P2: '#1898ff',
    P3: '#52c41a',
  }

  const actionLabels: Record<string, { text: string; color: string }> = {
    auto_reply: { text: '可自动回复', color: 'green' },
    suggested_reply: { text: '建议回复', color: 'cyan' },
    transfer: { text: '需转人工', color: 'orange' },
    escalate: { text: '紧急升级', color: 'red' },
    pending_review: { text: '待审核', color: 'default' },
  }

  const categoryLabels: Record<string, string> = {
    consult: '咨询',
    complaint: '投诉',
    suggestion: '建议',
    tech_support: '技术支持',
    refund: '退款',
    account: '账号问题',
    payment: '支付问题',
    product: '产品问题',
    logistics: '物流问题',
    other: '其他',
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-800">智能体演示</h1>
        <p className="text-gray-500 mt-1">体验工单智能分类、优先级判断和FAQ自动匹配功能</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Input Form */}
        <Card title="输入工单信息" className="border-0 shadow-md">
          <Form form={form} layout="vertical" onFinish={handleAnalyze}>
            <Form.Item
              name="title"
              label="工单标题"
              rules={[{ required: true, message: '请输入工单标题' }]}
            >
              <Input placeholder="如：支付失败怎么办？" />
            </Form.Item>

            <Form.Item
              name="content"
              label="工单内容"
              rules={[{ required: true, message: '请输入工单内容' }]}
            >
              <TextArea
                rows={6}
                placeholder="请详细描述您遇到的问题..."
              />
            </Form.Item>

            <Form.Item name="customer_id" label="客户ID（可选）">
              <Input placeholder="C001" />
            </Form.Item>

            <Form.Item className="mb-0">
              <Button
                type="primary"
                htmlType="submit"
                size="large"
                block
                loading={loading}
                icon={<RobotOutlined />}
              >
                开始AI分析
              </Button>
            </Form.Item>
          </Form>
        </Card>

        {/* Results */}
        <Card title="分析结果" className="border-0 shadow-md">
          {loading ? (
            <div className="flex flex-col items-center justify-center h-64">
              <Spin size="large" />
              <p className="mt-4 text-gray-500">AI正在分析中...</p>
            </div>
          ) : result ? (
            <div className="space-y-4">
              {/* Classification */}
              <div className="bg-blue-50 p-4 rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <QuestionCircleOutlined className="text-blue-500" />
                  <span className="font-medium">工单分类</span>
                </div>
                <div className="flex items-center gap-3">
                  <Tag color="blue" className="text-base px-3 py-1">
                    {categoryLabels[result.classification?.category] || result.classification?.category}
                  </Tag>
                  <span className="text-sm text-gray-500">
                    置信度：{(result.classification?.confidence * 100).toFixed(1)}%
                  </span>
                </div>
                {result.classification?.reasoning && (
                  <p className="mt-2 text-sm text-gray-600">{result.classification.reasoning}</p>
                )}
              </div>

              {/* Priority */}
              <div className="bg-orange-50 p-4 rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <ClockCircleOutlined className="text-orange-500" />
                  <span className="font-medium">优先级评估</span>
                </div>
                <div className="flex items-center gap-3">
                  <Tag color={priorityColors[result.priority?.priority]} className="text-base px-3 py-1">
                    {result.priority?.priority}
                  </Tag>
                  <span className="text-sm text-gray-500">
                    SLA：{result.priority?.sla_hours}小时
                  </span>
                </div>
                {result.priority?.reasoning && (
                  <p className="mt-2 text-sm text-gray-600">{result.priority.reasoning}</p>
                )}
              </div>

              {/* Production Line */}
              <div className="bg-purple-50 p-4 rounded-lg">
                <div className="flex items-center gap-2 mb-2">
                  <ThunderboltOutlined className="text-purple-500" />
                  <span className="font-medium">生产线识别</span>
                </div>
                <Tag color="purple" className="text-base px-3 py-1">
                  {result.production_line?.production_line}
                </Tag>
                <span className="ml-2 text-sm text-gray-500">
                  置信度：{(result.production_line?.confidence * 100).toFixed(1)}%
                </span>
              </div>

              {/* Team Assignment */}
              {result.recommended_team_name && (
                <div className="bg-green-50 p-4 rounded-lg">
                  <div className="flex items-center gap-2 mb-2">
                    <TeamOutlined className="text-green-500" />
                    <span className="font-medium">建议分配</span>
                  </div>
                  <Tag color="green" className="text-base px-3 py-1">
                    {result.recommended_team_name}
                  </Tag>
                </div>
              )}

              {/* Action Suggestion */}
              <div className="p-4 rounded-lg bg-gray-50">
                <div className="font-medium mb-2">处理建议</div>
                <Tag
                  color={actionLabels[result.suggested_action]?.color}
                  className="text-base px-3 py-1"
                >
                  {actionLabels[result.suggested_action]?.text}
                </Tag>
              </div>

              {/* FAQ Answer */}
              {result.faq_match?.matched && result.faq_match.answer && (
                <>
                  <Divider className="my-4" />
                  <div className="bg-cyan-50 p-4 rounded-lg">
                    <div className="flex items-center gap-2 mb-2">
                      <CheckCircleOutlined className="text-cyan-500" />
                      <span className="font-medium">FAQ匹配答案</span>
                    </div>
                    <p className="text-sm text-gray-700 whitespace-pre-wrap">
                      {result.faq_match.answer}
                    </p>
                    <div className="mt-2 text-xs text-gray-400">
                      匹配问题：{result.faq_match.matched_question}
                    </div>
                  </div>
                </>
              )}

              {/* Transfer Reason */}
              {result.needs_transfer && result.transfer_reason && (
                <>
                  <Divider className="my-4" />
                  <div className="bg-red-50 p-4 rounded-lg border border-red-200">
                    <div className="font-medium text-red-600 mb-1">需要转人工</div>
                    <p className="text-sm text-red-500">{result.transfer_reason}</p>
                  </div>
                </>
              )}

              {/* Processing Info */}
              <div className="text-xs text-gray-400 text-center">
                处理时间：{result.processing_time_ms?.toFixed(0)}ms | 模型：{result.model_used}
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-64 text-gray-400">
              <RobotOutlined className="text-5xl mb-4" />
              <p>输入工单信息，点击分析按钮</p>
              <p className="text-sm mt-2">即可体验AI智能分析功能</p>
            </div>
          )}
        </Card>
      </div>

      {/* Capabilities */}
      <Card title="智能体能力" className="border-0 shadow-md">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { icon: '🔍', title: '工单分类', desc: '自动识别工单类型' },
            { icon: '⚡', title: '优先级判断', desc: '多维度评估紧急程度' },
            { icon: '🤖', title: 'FAQ匹配', desc: '智能问答自动答复' },
            { icon: '📋', title: '工单分流', desc: '自动分配到对应团队' },
          ].map((item, index) => (
            <div key={index} className="text-center p-4 bg-gray-50 rounded-lg">
              <div className="text-3xl mb-2">{item.icon}</div>
              <div className="font-medium">{item.title}</div>
              <div className="text-sm text-gray-500">{item.desc}</div>
            </div>
          ))}
        </div>
      </Card>
    </div>
  )
}

export default AgentDemo
