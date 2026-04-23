import { useEffect, useState } from 'react'
import { Row, Col, Card, Statistic, Table, Tag, Progress, Spin } from 'antd'
import {
  FileTextOutlined,
  ClockCircleOutlined,
  CheckCircleOutlined,
  RobotOutlined,
  ArrowUpOutlined,
  RiseOutlined,
} from '@ant-design/icons'
import { Link } from 'react-router-dom'
import { ticketApi, faqApi } from '../api'
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip } from 'recharts'

const Dashboard = () => {
  const [loading, setLoading] = useState(true)
  const [stats, setStats] = useState<any>(null)
  const [faqStats, setFaqStats] = useState<any>(null)
  const [recentTickets, setRecentTickets] = useState<any[]>([])

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [ticketRes, faqRes, ticketListRes] = await Promise.all([
        ticketApi.stats(),
        faqApi.stats(),
        ticketApi.list({ page_size: 5 })
      ])
      setStats(ticketRes.data)
      setFaqStats(faqRes.data)
      setRecentTickets(ticketListRes.data.items)
    } catch (error) {
      console.error('Failed to load dashboard data:', error)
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

  const statusLabels: Record<string, { text: string; color: string }> = {
    pending: { text: '待处理', color: 'orange' },
    processing: { text: '处理中', color: 'blue' },
    auto_replied: { text: '自动答复', color: 'green' },
    transferred: { text: '已转人工', color: 'purple' },
    resolved: { text: '已解决', color: 'cyan' },
    closed: { text: '已关闭', color: 'default' },
  }

  const pieData = stats?.by_category
    ? Object.entries(stats.by_category).map(([name, value]) => ({ name, value }))
    : []

  const COLORS = ['#1898ff', '#52c41a', '#faad14', '#ff4d4f', '#722ed1', '#13c2c2', '#eb2f96']

  const columns = [
    {
      title: '工单标题',
      dataIndex: 'title',
      key: 'title',
      ellipsis: true,
      render: (text: string, record: any) => (
        <Link to={`/tickets/${record.id}`} className="text-primary-500 hover:text-primary-600">
          {text}
        </Link>
      ),
    },
    {
      title: '优先级',
      dataIndex: 'priority',
      key: 'priority',
      render: (priority: string) => (
        <Tag color={priorityColors[priority] || 'default'}>{priority || '-'}</Tag>
      ),
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const { text, color } = statusLabels[status] || { text: status, color: 'default' }
        return <Tag color={color}>{text}</Tag>
      },
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date: string) => new Date(date).toLocaleString('zh-CN'),
    },
  ]

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Spin size="large" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">工作台</h1>
          <p className="text-gray-500 mt-1">欢迎使用客服工单分流智能体系统</p>
        </div>
      </div>

      {/* Stats Cards */}
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={6}>
          <Card className="border-0 shadow-md hover:shadow-lg transition-shadow">
            <Statistic
              title={<span className="text-gray-500">总工单数</span>}
              value={stats?.total || 0}
              prefix={<FileTextOutlined className="text-primary-500" />}
              valueStyle={{ color: '#1898ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card className="border-0 shadow-md hover:shadow-lg transition-shadow">
            <Statistic
              title={<span className="text-gray-500">待处理</span>}
              value={stats?.by_status?.pending || 0}
              prefix={<ClockCircleOutlined className="text-orange-500" />}
              valueStyle={{ color: '#fa8c16' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card className="border-0 shadow-md hover:shadow-lg transition-shadow">
            <Statistic
              title={<span className="text-gray-500">处理中</span>}
              value={stats?.by_status?.processing || 0}
              prefix={<ArrowUpOutlined className="text-blue-500" />}
              valueStyle={{ color: '#1898ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card className="border-0 shadow-md hover:shadow-lg transition-shadow">
            <Statistic
              title={<span className="text-gray-500">FAQ匹配率</span>}
              value={faqStats?.average_success_rate || 0}
              suffix="%"
              prefix={<RobotOutlined className="text-green-500" />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
      </Row>

      {/* Charts */}
      <Row gutter={[16, 16]}>
        <Col xs={24} lg={12}>
          <Card title="工单类型分布" className="border-0 shadow-md">
            <div className="h-72">
              {pieData.length > 0 ? (
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={pieData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      paddingAngle={2}
                      dataKey="value"
                      label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                    >
                      {pieData.map((_, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex items-center justify-center h-full text-gray-400">暂无数据</div>
              )}
            </div>
          </Card>
        </Col>
        <Col xs={24} lg={12}>
          <Card title="优先级分布" className="border-0 shadow-md">
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={[
                  { name: 'P0', value: stats?.by_priority?.P0 || 0 },
                  { name: 'P1', value: stats?.by_priority?.P1 || 0 },
                  { name: 'P2', value: stats?.by_priority?.P2 || 0 },
                  { name: 'P3', value: stats?.by_priority?.P3 || 0 },
                ]}>
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="value" fill="#1898ff" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Card>
        </Col>
      </Row>

      {/* Team Load */}
      <Row gutter={[16, 16]}>
        <Col xs={24}>
          <Card title="客服组负载情况" className="border-0 shadow-md">
            <Row gutter={[16, 16]}>
              {[
                { name: '技术支持组', load: 12, max: 20 },
                { name: '售后客服组', load: 18, max: 30 },
                { name: '咨询解答组', load: 8, max: 25 },
                { name: '物流跟进组', load: 5, max: 15 },
                { name: '综合处理组', load: 10, max: 20 },
              ].map((team) => (
                <Col xs={24} sm={12} lg={4} key={team.name}>
                  <div className="text-center">
                    <p className="text-sm text-gray-600 mb-2">{team.name}</p>
                    <Progress
                      percent={(team.load / team.max) * 100}
                      size="small"
                      strokeColor={team.load / team.max > 0.8 ? '#fa8c16' : '#1898ff'}
                    />
                    <p className="text-xs text-gray-400 mt-1">
                      {team.load} / {team.max}
                    </p>
                  </div>
                </Col>
              ))}
            </Row>
          </Card>
        </Col>
      </Row>

      {/* Recent Tickets */}
      <Card
        title="最新工单"
        extra={<Link to="/tickets" className="text-primary-500">查看全部</Link>}
        className="border-0 shadow-md"
      >
        <Table
          columns={columns}
          dataSource={recentTickets}
          rowKey="id"
          pagination={false}
        />
      </Card>
    </div>
  )
}

export default Dashboard
