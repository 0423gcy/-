import { useEffect, useState } from 'react'
import { Table, Card, Tag, Button, Avatar, Space, Modal, Form, Input, Select, message, Popconfirm } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, UserOutlined } from '@ant-design/icons'
import { userApi } from '../../api'
import { useAuthStore } from '../../store/auth'

const UserList = () => {
  const { user } = useAuthStore()
  const isAdmin = user?.role === 'admin'
  const [loading, setLoading] = useState(false)
  const [users, setUsers] = useState<any[]>([])
  const [pagination, setPagination] = useState({ total: 0, current: 1, pageSize: 20 })
  const [modalVisible, setModalVisible] = useState(false)
  const [editingUser, setEditingUser] = useState<any>(null)
  const [form] = Form.useForm()

  useEffect(() => {
    loadUsers()
  }, [pagination.current])

  const loadUsers = async () => {
    setLoading(true)
    try {
      const response = await userApi.list({
        page: pagination.current,
        page_size: pagination.pageSize,
      })
      setUsers(response.data.items)
      setPagination((prev) => ({ ...prev, total: response.data.total }))
    } catch (error) {
      message.error('加载用户失败')
    } finally {
      setLoading(false)
    }
  }

  const handleEdit = (record: any) => {
    setEditingUser(record)
    form.setFieldsValue(record)
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await userApi.delete(id)
      message.success('停用成功')
      loadUsers()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const handleSubmit = async (values: any) => {
    try {
      if (editingUser) {
        await userApi.update(editingUser.id, values)
        message.success('更新成功')
      } else {
        await userApi.create(values)
        message.success('创建成功')
      }
      setModalVisible(false)
      form.resetFields()
      setEditingUser(null)
      loadUsers()
    } catch (error: any) {
      message.error(error.response?.data?.detail || '操作失败')
    }
  }

  const roleLabels: Record<string, { text: string; color: string }> = {
    admin: { text: '管理员', color: 'red' },
    manager: { text: '主管', color: 'purple' },
    agent: { text: '客服', color: 'blue' },
    viewer: { text: '访客', color: 'default' },
  }

  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 60,
    },
    {
      title: '用户',
      dataIndex: 'username',
      key: 'username',
      render: (text: string, record: any) => (
        <div className="flex items-center gap-3">
          <Avatar style={{ backgroundColor: '#1898ff' }} icon={<UserOutlined />} />
          <div>
            <div className="font-medium">{text}</div>
            <div className="text-xs text-gray-400">{record.email}</div>
          </div>
        </div>
      ),
    },
    {
      title: '姓名',
      dataIndex: 'full_name',
      key: 'full_name',
      render: (text: string) => text || '-',
    },
    {
      title: '角色',
      dataIndex: 'role',
      key: 'role',
      width: 100,
      render: (role: string) => {
        const { text, color } = roleLabels[role] || { text: role, color: 'default' }
        return <Tag color={color}>{text}</Tag>
      },
    },
    {
      title: '工单数',
      key: 'tickets',
      width: 100,
      render: (_: any, record: any) => (
        <span>{record.current_tickets} / {record.max_tickets}</span>
      ),
    },
    {
      title: '状态',
      key: 'status',
      width: 100,
      render: (_: any, record: any) => (
        <Space direction="vertical" size={0}>
          <Tag color={record.is_active ? 'green' : 'default'}>
            {record.is_active ? '启用' : '停用'}
          </Tag>
          <Tag color={record.is_online ? 'cyan' : 'default'}>
            {record.is_online ? '在线' : '离线'}
          </Tag>
        </Space>
      ),
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      render: (_: any, record: any) => (
        isAdmin && (
          <Space size="small">
            <Button type="text" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
              编辑
            </Button>
            <Popconfirm
              title="确定停用此用户？"
              onConfirm={() => handleDelete(record.id)}
            >
              <Button type="text" size="small" danger icon={<DeleteOutlined />}>
                停用
              </Button>
            </Popconfirm>
          </Space>
        )
      ),
    },
  ]

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-800">用户管理</h1>
        {isAdmin && (
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => {
              setEditingUser(null)
              form.resetFields()
              setModalVisible(true)
            }}
          >
            添加用户
          </Button>
        )}
      </div>

      <Card className="border-0 shadow-md">
        <Table
          columns={columns}
          dataSource={users}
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

      <Modal
        title={editingUser ? '编辑用户' : '添加用户'}
        open={modalVisible}
        onCancel={() => {
          setModalVisible(false)
          form.resetFields()
          setEditingUser(null)
        }}
        footer={null}
        width={500}
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Form.Item
            name="username"
            label="用户名"
            rules={[{ required: true, message: '请输入用户名' }]}
          >
            <Input placeholder="请输入用户名" disabled={!!editingUser} />
          </Form.Item>

          {!editingUser && (
            <Form.Item
              name="password"
              label="密码"
              rules={[{ required: !editingUser, message: '请输入密码' }]}
            >
              <Input.Password placeholder="请输入密码" />
            </Form.Item>
          )}

          <Form.Item
            name="email"
            label="邮箱"
            rules={[
              { required: true, message: '请输入邮箱' },
              { type: 'email', message: '请输入有效的邮箱地址' },
            ]}
          >
            <Input placeholder="请输入邮箱" />
          </Form.Item>

          <Form.Item name="full_name" label="姓名">
            <Input placeholder="请输入姓名" />
          </Form.Item>

          <Form.Item name="phone" label="电话">
            <Input placeholder="请输入电话" />
          </Form.Item>

          <Form.Item name="role" label="角色" initialValue="agent">
            <Select
              options={[
                { value: 'admin', label: '管理员' },
                { value: 'manager', label: '主管' },
                { value: 'agent', label: '客服' },
                { value: 'viewer', label: '访客' },
              ]}
            />
          </Form.Item>

          <Form.Item className="mb-0">
            <div className="flex justify-end gap-4">
              <Button onClick={() => setModalVisible(false)}>取消</Button>
              <Button type="primary" htmlType="submit">
                {editingUser ? '更新' : '创建'}
              </Button>
            </div>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default UserList
