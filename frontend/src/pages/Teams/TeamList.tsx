import { useEffect, useState } from 'react'
import { Table, Card, Tag, Button, Progress, Space, Modal, Form, Input, message, Popconfirm } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, ReloadOutlined, TeamOutlined } from '@ant-design/icons'
import { teamApi } from '../../api'
import { useAuthStore } from '../../store/auth'

const TeamList = () => {
  const { user } = useAuthStore()
  const isAdmin = user?.role === 'admin'
  const [loading, setLoading] = useState(false)
  const [teams, setTeams] = useState<any[]>([])
  const [modalVisible, setModalVisible] = useState(false)
  const [editingTeam, setEditingTeam] = useState<any>(null)
  const [form] = Form.useForm()

  useEffect(() => {
    loadTeams()
  }, [])

  const loadTeams = async () => {
    setLoading(true)
    try {
      const response = await teamApi.list()
      setTeams(response.data.items)
    } catch (error) {
      message.error('加载团队失败')
    } finally {
      setLoading(false)
    }
  }

  const handleEdit = (record: any) => {
    setEditingTeam(record)
    form.setFieldsValue(record)
    setModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await teamApi.delete(id)
      message.success('删除成功')
      loadTeams()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const handleSubmit = async (values: any) => {
    try {
      if (editingTeam) {
        await teamApi.update(editingTeam.id, values)
        message.success('更新成功')
      } else {
        await teamApi.create(values)
        message.success('创建成功')
      }
      setModalVisible(false)
      form.resetFields()
      setEditingTeam(null)
      loadTeams()
    } catch (error) {
      message.error('操作失败')
    }
  }

  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 60,
    },
    {
      title: '团队名称',
      dataIndex: 'name',
      key: 'name',
      render: (text: string, record: any) => (
        <div className="flex items-center gap-2">
          <TeamOutlined className="text-blue-500" />
          <span className="font-medium">{text}</span>
        </div>
      ),
    },
    {
      title: '描述',
      dataIndex: 'description',
      key: 'description',
      ellipsis: true,
    },
    {
      title: '负责类型',
      dataIndex: 'categories',
      key: 'categories',
      width: 200,
      render: (text: string) => (
        text ? text.split(',').map((cat: string, i: number) => (
          <Tag key={i} className="mr-1">{cat.trim()}</Tag>
        )) : '-'
      ),
    },
    {
      title: '负载情况',
      key: 'load',
      width: 180,
      render: (_: any, record: any) => {
        const percent = (record.current_load / record.max_capacity) * 100
        const color = percent > 80 ? '#ff4d4f' : percent > 50 ? '#faad14' : '#52c41a'
        return (
          <div className="w-full">
            <Progress
              percent={percent}
              size="small"
              strokeColor={color}
              format={(p) => `${record.current_load}/${record.max_capacity}`}
            />
          </div>
        )
      },
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      width: 80,
      render: (active: boolean) => (
        <Tag color={active ? 'green' : 'default'}>{active ? '启用' : '停用'}</Tag>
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
              title="确定停用此团队？"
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
        <h1 className="text-2xl font-bold text-gray-800">客服组管理</h1>
        {isAdmin && (
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => {
              setEditingTeam(null)
              form.resetFields()
              setModalVisible(true)
            }}
          >
            添加团队
          </Button>
        )}
      </div>

      <Card className="border-0 shadow-md">
        <Table
          columns={columns}
          dataSource={teams}
          rowKey="id"
          loading={loading}
          pagination={false}
        />
      </Card>

      <Modal
        title={editingTeam ? '编辑团队' : '添加团队'}
        open={modalVisible}
        onCancel={() => {
          setModalVisible(false)
          form.resetFields()
          setEditingTeam(null)
        }}
        footer={null}
        width={500}
      >
        <Form form={form} layout="vertical" onFinish={handleSubmit}>
          <Form.Item
            name="name"
            label="团队名称"
            rules={[{ required: true, message: '请输入团队名称' }]}
          >
            <Input placeholder="请输入团队名称" />
          </Form.Item>

          <Form.Item name="description" label="描述">
            <Input.TextArea rows={2} placeholder="请输入团队描述" />
          </Form.Item>

          <Form.Item name="categories" label="负责类型">
            <Input placeholder="类型，逗号分隔，如：tech_support,consult" />
          </Form.Item>

          <Form.Item name="production_lines" label="负责生产线">
            <Input placeholder="生产线，逗号分隔" />
          </Form.Item>

          <Form.Item name="max_capacity" label="最大容量" initialValue={20}>
            <Input type="number" placeholder="最大容量" />
          </Form.Item>

          <Form.Item className="mb-0">
            <div className="flex justify-end gap-4">
              <Button onClick={() => setModalVisible(false)}>取消</Button>
              <Button type="primary" htmlType="submit">
                {editingTeam ? '更新' : '创建'}
              </Button>
            </div>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default TeamList
