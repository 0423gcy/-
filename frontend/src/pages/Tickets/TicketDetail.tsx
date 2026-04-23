import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Descriptions, Tag, Button, Spin, message, Modal, Empty } from 'antd'
import {
  ArrowLeftOutlined,
  SyncOutlined,
  SendOutlined,
  RobotOutlined,
  ClockCircleOutlined,
  TeamOutlined,
} from '@ant-design/icons'
import { ticketApi } from '../../api'
import { useNotificationStore } from '../../store/notification'
import dayjs from 'dayjs'

const TicketDetail = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [loading, setLoading] = useState(true)
  const [processing, setProcessing] = useState(false)
  const [ticket, setTicket] = useState<any>(null)
  const { refreshCount } = useNotificationStore()

  useEffect(() => {
    loadTicket()
  }, [id])

  const loadTicket = async () => {
    if (!id) return
    setLoading(true)
    try {
      const response = await ticketApi.get(parseInt(id))
      setTicket(response.data)
    } catch (error) {
      message.error('加载工单详情失败')
    } finally {
      setLoading(false)
    }
  }

  const handleProcess = async () => {
    if (!id) return
    setProcessing(true)
    try {
      await ticketApi.process(parseInt(id), 'analyze')
      message.success('AI分析完成')
      loadTicket()
      refreshCount()  // 刷新通知数量
    } catch (error) {
      message.error('分析失败')
    } finally {
      setProcessing(false)
    }
  }

  const handleTransfer = async () => {
    if (!id) return
    Modal.confirm({
      title: '转人工处理',
      content: '确定将此工单转交给人工客服处理吗？',
      onOk: async () => {
        try {
          await ticketApi.transfer(parseInt(id), '用户请求转人工')
          message.success('已转人工处理')
          loadTicket()
          refreshCount()  // 刷新通知数量
        } catch (error) {
          message.error('转人工失败')
        }
      },
    })
  }

  const priorityColors: Record<string, string> = {
    P0: '#ff4d4f',
    P1: '#fa8c16',
    P2: '#1898ff',
    P3: '#52c41a',
  }

  const statusLabels: Record<string, { text: string; color: string }> = {
    pending: { text: '待处理', color: 'orange' },
    processing: { text: '处理中', color: 'blue' },
    auto_replied: { text: '自动答复', color: 'green' },
    transferred: { text: '已转人工', color: 'purple' },
    resolved: { text: '已解决', color: 'cyan' },
    closed: { text: '已关闭', color: 'default' },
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

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Spin size="large" />
      </div>
    )
  }

  if (!ticket) {
    return <Empty description="工单不存在" />
  }

  const analysis = ticket.analysis_result || {}

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/tickets')}>
          返回列表
        </Button>
        <div className="flex gap-2">
          <Button icon={<RobotOutlined />} onClick={handleProcess} loading={processing}>
            AI分析
          </Button>
          <Button icon={<SendOutlined />} onClick={handleTransfer}>
            转人工
          </Button>
        </div>
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column */}
        <div className="lg:col-span-2 space-y-6">
          <Card title="工单信息" className="border-0 shadow-md">
            <Descriptions column={2}>
              <Descriptions.Item label="工单ID">{ticket.id}</Descriptions.Item>
              <Descriptions.Item label="状态">
                <Tag color={statusLabels[ticket.status]?.color}>
                  {statusLabels[ticket.status]?.text || ticket.status}
                </Tag>
              </Descriptions.Item>
              <Descriptions.Item label="工单标题" span={2}>
                <span className="font-medium">{ticket.title}</span>
              </Descriptions.Item>
              <Descriptions.Item label="工单内容" span={2}>
                <div className="bg-gray-50 p-4 rounded-lg">{ticket.content}</div>
              </Descriptions.Item>
              <Descriptions.Item label="客户ID">{ticket.customer_id || '-'}</Descriptions.Item>
              <Descriptions.Item label="客户名称">{ticket.customer_name || '-'}</Descriptions.Item>
              <Descriptions.Item label="创建时间">
                {dayjs(ticket.created_at).format('YYYY-MM-DD HH:mm:ss')}
              </Descriptions.Item>
            </Descriptions>
          </Card>

          {/* AI Analysis */}
          {analysis.classification && (
            <Card title="AI分析结果" className="border-0 shadow-md">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-blue-50 p-4 rounded-lg">
                  <div className="flex items-center gap-2 mb-2">
                    <RobotOutlined className="text-blue-500" />
                    <span className="font-medium">分类结果</span>
                  </div>
                  <Tag color="blue" className="text-base px-3 py-1">
                    {categoryLabels[analysis.classification?.category] || analysis.classification?.category}
                  </Tag>
                  <div className="mt-2 text-sm text-gray-500">
                    置信度：{(analysis.classification?.confidence * 100).toFixed(1)}%
                  </div>
                </div>

                <div className="bg-orange-50 p-4 rounded-lg">
                  <div className="flex items-center gap-2 mb-2">
                    <ClockCircleOutlined className="text-orange-500" />
                    <span className="font-medium">优先级</span>
                  </div>
                  <Tag color={priorityColors[analysis.priority?.priority] || 'default'} className="text-base px-3 py-1">
                    {analysis.priority?.priority || '-'}
                  </Tag>
                  <div className="mt-2 text-sm text-gray-500">
                    SLA：{analysis.priority?.sla_hours || '-'}小时
                  </div>
                </div>

                <div className="bg-green-50 p-4 rounded-lg">
                  <div className="flex items-center gap-2 mb-2">
                    <TeamOutlined className="text-green-500" />
                    <span className="font-medium">分配团队</span>
                  </div>
                  <div className="font-medium">
                    {analysis.routing?.recommended_team_name || '-'}
                  </div>
                </div>
              </div>

              {analysis.routing?.auto_reply && (
                <div className="mt-4">
                  <div className="text-sm font-medium text-gray-600 mb-2">建议回复</div>
                  <div className="bg-green-50 p-4 rounded-lg border border-green-200">
                    <p className="text-sm text-gray-700 whitespace-pre-wrap">{analysis.routing.auto_reply}</p>
                  </div>
                </div>
              )}

              {analysis.routing?.needs_transfer && (
                <div className="mt-4 p-4 bg-red-50 rounded-lg border border-red-200">
                  <div className="text-sm font-medium text-red-600 mb-1">需要转人工</div>
                  <div className="text-sm text-red-500">{analysis.routing.transfer_reason}</div>
                </div>
              )}
            </Card>
          )}
        </div>

        {/* Right Column */}
        <div className="space-y-6">
          <Card title="工单分类" className="border-0 shadow-md">
            <div className="space-y-4">
              <div>
                <div className="text-sm text-gray-500 mb-1">类型</div>
                <Tag color="blue">{categoryLabels[ticket.category] || ticket.category || '未分类'}</Tag>
              </div>
              <div>
                <div className="text-sm text-gray-500 mb-1">优先级</div>
                <Tag color={priorityColors[ticket.priority] || 'default'}>
                  {ticket.priority || '未评估'}
                </Tag>
              </div>
              <div>
                <div className="text-sm text-gray-500 mb-1">生产线</div>
                <span>{ticket.production_line || '-'}</span>
              </div>
            </div>
          </Card>
        </div>
      </div>
    </div>
  )
}

export default TicketDetail
