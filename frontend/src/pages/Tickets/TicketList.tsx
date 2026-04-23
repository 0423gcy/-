import { useEffect, useState } from 'react'
import { Table, Button, Tag, Space, Input, Select, Card, message, Modal, Popconfirm } from 'antd'
import { PlusOutlined, ReloadOutlined, SyncOutlined, DeleteOutlined, EyeOutlined, SendOutlined, CheckCircleOutlined } from '@ant-design/icons'
import { Link, useNavigate } from 'react-router-dom'
import { ticketApi } from '../../api'
import { useNotificationStore } from '../../store/notification'
import dayjs from 'dayjs'

const TicketList = () => {
  const [loading, setLoading] = useState(false)
  const [tickets, setTickets] = useState<any[]>([])
  const [pagination, setPagination] = useState({ total: 0, current: 1, pageSize: 20 })
  const [filters, setFilters] = useState({ status: '', category: '', priority: '' })
  const [searchText, setSearchText] = useState('')
  const { refreshCount } = useNotificationStore()

  useEffect(() => {
    loadTickets()
  }, [pagination.current, filters, searchText])

  const loadTickets = async () => {
    setLoading(true)
    try {
      const params: any = {
        page: pagination.current,
        page_size: pagination.pageSize,
      }
      if (filters.status) params.status = filters.status
      if (filters.category) params.category = filters.category
      if (filters.priority) params.priority = filters.priority
      if (searchText) params.search = searchText
      
      const response = await ticketApi.list(params)
      setTickets(response.data.items)
      setPagination((prev) => ({ ...prev, total: response.data.total }))
    } catch (error) {
      message.error('加载工单失败')
    } finally {
      setLoading(false)
    }
  }

  const handleProcess = async (id: number) => {
    try {
      await ticketApi.process(id, 'analyze')
      message.success('工单分析完成')
      loadTickets()
      refreshCount()  // 刷新通知数量
    } catch (error) {
      message.error('处理失败')
    }
  }

  const handleDelete = async (id: number) => {
    try {
      await ticketApi.delete(id)
      message.success('删除成功')
      loadTickets()
      refreshCount()  // 刷新通知数量
    } catch (error) {
      message.error('删除失败')
    }
  }

  const handleComplete = async (id: number) => {
    try {
      await ticketApi.updateStatus(id, 'resolved')
      message.success('工单已标记为已完成')
      loadTickets()
      refreshCount()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const handleBatchProcess = async () => {
    const selectedRows = [] // In real app, track selection
    if (selectedRows.length === 0) {
      message.warning('请先选择要处理的工单')
      return
    }
    setLoading(true)
    try {
      await ticketApi.list({ page_size: 100 })
      message.success('批量处理完成')
      loadTickets()
    } catch (error) {
      message.error('批量处理失败')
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

  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 60,
    },
    {
      title: '工单标题',
      dataIndex: 'title',
      key: 'title',
      ellipsis: true,
      width: 250,
      render: (text: string, record: any) => (
        <Link to={`/tickets/${record.id}`} className="text-primary-500 hover:text-primary-600 font-medium">
          {text}
        </Link>
      ),
    },
    {
      title: '类型',
      dataIndex: 'category',
      key: 'category',
      width: 100,
      render: (cat: string) => categoryLabels[cat] || cat || '-',
    },
    {
      title: '优先级',
      dataIndex: 'priority',
      key: 'priority',
      width: 80,
      render: (priority: string) => (
        priority ? <Tag color={priorityColors[priority]}>{priority}</Tag> : '-'
      ),
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: string) => {
        const { text, color } = statusLabels[status] || { text: status, color: 'default' }
        return <Tag color={color}>{text}</Tag>
      },
    },
    {
      title: '客户',
      dataIndex: 'customer_name',
      key: 'customer_name',
      width: 100,
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 160,
      render: (date: string) => dayjs(date).format('YYYY-MM-DD HH:mm'),
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      render: (_: any, record: any) => (
        <Space size="small" className="flex-nowrap">
          <Link to={`/tickets/${record.id}`}>
            <Button type="text" size="small" icon={<EyeOutlined />}>查看</Button>
          </Link>
          {record.status === 'pending' && (
            <Button
              type="text"
              size="small"
              icon={<SyncOutlined spin={loading} />}
              onClick={() => handleProcess(record.id)}
              loading={loading}
            >
              分析
            </Button>
          )}
          {['pending', 'processing', 'auto_replied', 'transferred'].includes(record.status) && (
            <Button
              type="text"
              size="small"
              icon={<CheckCircleOutlined />}
              onClick={() => handleComplete(record.id)}
            >
              完成
            </Button>
          )}
          <Popconfirm
            title="确定删除此工单？"
            onConfirm={() => handleDelete(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button type="text" size="small" danger icon={<DeleteOutlined />}>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-800">工单管理</h1>
        <Link to="/tickets/create">
          <Button type="primary" icon={<PlusOutlined />}>创建工单</Button>
        </Link>
      </div>

      <Card className="border-0 shadow-md">
        {/* Filters */}
        <div className="flex flex-wrap gap-4 mb-4">
          <Input.Search
            placeholder="搜索工单标题或内容"
            className="!w-64"
            allowClear
            onSearch={(value) => {
              setSearchText(value)
              setPagination({ ...pagination, current: 1 })
            }}
          />
          <Select
            placeholder="状态"
            className="!w-32"
            allowClear
            value={filters.status || undefined}
            onChange={(value) => setFilters({ ...filters, status: value || '' })}
            options={[
              { value: 'pending', label: '待处理' },
              { value: 'processing', label: '处理中' },
              { value: 'auto_replied', label: '自动答复' },
              { value: 'transferred', label: '已转人工' },
              { value: 'resolved', label: '已解决' },
              { value: 'closed', label: '已关闭' },
            ]}
          />
          <Select
            placeholder="类型"
            className="!w-32"
            allowClear
            value={filters.category || undefined}
            onChange={(value) => setFilters({ ...filters, category: value || '' })}
            options={Object.entries(categoryLabels).map(([value, label]) => ({ value, label }))}
          />
          <Select
            placeholder="优先级"
            className="!w-32"
            allowClear
            value={filters.priority || undefined}
            onChange={(value) => setFilters({ ...filters, priority: value || '' })}
            options={[
              { value: 'P0', label: 'P0 紧急' },
              { value: 'P1', label: 'P1 高' },
              { value: 'P2', label: 'P2 中' },
              { value: 'P3', label: 'P3 低' },
            ]}
          />
          <Button icon={<ReloadOutlined />} onClick={loadTickets}>刷新</Button>
        </div>

        {/* Table */}
        <Table
          columns={columns}
          dataSource={tickets}
          rowKey="id"
          loading={loading}
          scroll={{ x: 'max-content' }}
          pagination={{
            ...pagination,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 条`,
            onChange: (page, pageSize) => setPagination({ ...pagination, current: page, pageSize }),
          }}
        />
      </Card>
    </div>
  )
}

export default TicketList
