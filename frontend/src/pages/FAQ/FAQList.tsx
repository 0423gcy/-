import { useEffect, useState } from 'react'
import { Table, Button, Tag, Space, Input, Select, Card, message, Modal, Form, Popconfirm, Tooltip } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, SearchOutlined, ReloadOutlined, CheckCircleOutlined } from '@ant-design/icons'
import { faqApi } from '../../api'
import dayjs from 'dayjs'

const FAQList = () => {
  const [loading, setLoading] = useState(false)
  const [faqs, setFaqs] = useState<any[]>([])
  const [pagination, setPagination] = useState({ total: 0, current: 1, pageSize: 20 })
  const [filters, setFilters] = useState({ category: '', is_active: undefined as boolean | undefined })
  const [searchText, setSearchText] = useState('')
  const [modalVisible, setModalVisible] = useState(false)
  const [editingFaq, setEditingFaq] = useState<any>(null)
  const [form] = Form.useForm()

  useEffect(() => {
    loadFAQs()
  }, [pagination.current, filters])

  const loadFAQs = async () => {
    setLoading(true)
    try {
      const params: any = {
        page: pagination.current,
        page_size: pagination.pageSize,
      }
      if (filters.category) params.category = filters.category
      if (filters.is_active !== undefined) params.is_active = filters.is_active
      if (searchText) params.search = searchText
      
      const response = await faqApi.list(params)
      setFaqs(response.data.items)
      setPagination((prev) => ({ ...prev, total: response.data.total }))
    } catch (error) {
      message.error('加载FAQ失败')
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = async (value: string) => {
    setSearchText(value)
    setPagination((prev) => ({ ...prev, current: 1 }))
    if (!value.trim()) {
      loadFAQs()
      return
    }
    setLoading(true)
    try {
      const response = await faqApi.search(value)
      setFaqs(response.data.results)
      setPagination((prev) => ({ ...prev, total: response.data.total }))
    } catch (error) {
      message.error('搜索失败')
    } finally {
      setLoading(false)
    }
  }

  const handleEdit = (record: any) => {
    setEditingFaq(record)
    form.setFieldsValue(record)
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await faqApi.delete(id)
      message.success('删除成功')
      loadFAQs()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const handleToggle = async (id: number) => {
    try {
      await faqApi.toggle(id)
      message.success('状态更新成功')
      loadFAQs()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const handleSubmit = async (values: any) => {
    try {
      if (editingFaq) {
        await faqApi.update(editingFaq.id, values)
        message.success('更新成功')
      } else {
        await faqApi.create(values)
        message.success('创建成功')
      }
      setModalVisible(false)
      form.resetFields()
      setEditingFaq(null)
      loadFAQs()
    } catch (error) {
      message.error('操作失败')
    }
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
      title: '问题',
      dataIndex: 'question',
      key: 'question',
      ellipsis: true,
      render: (text: string) => (
        <Tooltip title={text}>
          <span className="font-medium">{text}</span>
        </Tooltip>
      ),
    },
    {
      title: '答案',
      dataIndex: 'answer',
      key: 'answer',
      ellipsis: true,
      render: (text: string) => (
        <Tooltip title={text}>
          <span className="text-gray-500">{text}</span>
        </Tooltip>
      ),
    },
    {
      title: '分类',
      dataIndex: 'category',
      key: 'category',
      width: 100,
      render: (cat: string) => categoryLabels[cat] || cat || '-',
    },
    {
      title: '关键词',
      dataIndex: 'keywords',
      key: 'keywords',
      width: 150,
      ellipsis: true,
      render: (text: string) => (
        text ? text.split(',').slice(0, 3).map((kw: string, i: number) => (
          <Tag key={i} className="mr-1">{kw.trim()}</Tag>
        )) : '-'
      ),
    },
    {
      title: '匹配率',
      dataIndex: 'success_rate',
      key: 'success_rate',
      width: 100,
      render: (rate: number) => (
        <span className={rate > 0.7 ? 'text-green-500' : rate > 0.4 ? 'text-orange-500' : 'text-gray-400'}>
          {(rate * 100).toFixed(1)}%
        </span>
      ),
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      width: 80,
      render: (active: boolean) => (
        <Tag color={active ? 'green' : 'default'}>{active ? '启用' : '禁用'}</Tag>
      ),
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      render: (_: any, record: any) => (
        <Space size="small">
          <Button type="text" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
            编辑
          </Button>
          <Popconfirm
            title="确定删除此FAQ？"
            onConfirm={() => handleDelete(record.id)}
          >
            <Button type="text" size="small" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-800">FAQ管理</h1>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={() => {
            setEditingFaq(null)
            form.resetFields()
            setModalVisible(true)
          }}
        >
          添加FAQ
        </Button>
      </div>

      <Card className="border-0 shadow-md">
        {/* Filters */}
        <div className="flex flex-wrap gap-4 mb-4">
          <Input.Search
            placeholder="搜索问题或答案"
            className="!w-64"
            allowClear
            onSearch={handleSearch}
          />
          <Select
            placeholder="分类"
            className="!w-32"
            allowClear
            value={filters.category || undefined}
            onChange={(value) => setFilters({ ...filters, category: value || '' })}
            options={Object.entries(categoryLabels).map(([value, label]) => ({ value, label }))}
          />
          <Select
            placeholder="状态"
            className="!w-28"
            allowClear
            value={filters.is_active}
            onChange={(value) => setFilters({ ...filters, is_active: value })}
            options={[
              { value: true, label: '启用' },
              { value: false, label: '禁用' },
            ]}
          />
          <Button icon={<ReloadOutlined />} onClick={loadFAQs}>刷新</Button>
        </div>

        {/* Table */}
        <Table
          columns={columns}
          dataSource={faqs}
          rowKey="id"
          loading={loading}
          pagination={{
            ...pagination,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 条`,
            onChange: (page, pageSize) => setPagination({ ...pagination, current: page, pageSize }),
          }}
        />
      </Card>

      {/* Modal */}
      <Modal
        title={editingFaq ? '编辑FAQ' : '添加FAQ'}
        open={modalVisible}
        onCancel={() => {
          setModalVisible(false)
          form.resetFields()
          setEditingFaq(null)
        }}
        footer={null}
        width={600}
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Form.Item
            name="question"
            label="问题"
            rules={[{ required: true, message: '请输入问题' }]}
          >
            <Input.TextArea rows={2} placeholder="请输入常见问题" />
          </Form.Item>

          <Form.Item
            name="answer"
            label="答案"
            rules={[{ required: true, message: '请输入答案' }]}
          >
            <Input.TextArea rows={4} placeholder="请输入标准答案" />
          </Form.Item>

          <div className="grid grid-cols-2 gap-4">
            <Form.Item name="category" label="分类">
              <Select
                placeholder="选择分类"
                options={Object.entries(categoryLabels).map(([value, label]) => ({ value, label }))}
              />
            </Form.Item>
          </div>

          <Form.Item name="keywords" label="关键词">
            <Input placeholder="关键词，逗号分隔，如：密码,修改,忘记" />
          </Form.Item>

          <Form.Item className="mb-0">
            <div className="flex justify-end gap-4">
              <Button onClick={() => setModalVisible(false)}>取消</Button>
              <Button type="primary" htmlType="submit">
                {editingFaq ? '更新' : '创建'}
              </Button>
            </div>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default FAQList
