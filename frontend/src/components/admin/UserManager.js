import React, { useState, useEffect } from 'react';
import { adminService } from '../../services/api';
import Loading from '../common/Loading';

const UserManager = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadUsers = async () => {
    setLoading(true);
    try {
      const data = await adminService.getUsers();
      if (Array.isArray(data)) {
        setUsers(data);
      } else {
        console.warn('Нестандартный формат пользователей:', data);
        setUsers([]);
      }
    } catch (error) {
      console.error('Ошибка загрузки пользователей:', error);
      setUsers([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUsers();
  }, []);

  if (loading) {
    return <Loading />;
  }

  if (!users.length) {
    return <div>Пользователи не найдены :(</div>;
  }

  return (
    <div>
      <h2>Управление пользователями</h2>
      <table>
        <thead>
          <tr>
            <th>Имя</th>
            <th>Email</th>
            <th>Должность</th>
            <th>Отдел</th>
            <th>Роль</th>
            <th>Дата регистрации</th>
          </tr>
        </thead>
        <tbody>
          {users.map((user) => (
            <tr key={user.id}>
              <td>{user.full_name || '-'}</td>
              <td>{user.email || '-'}</td>
              <td>{user.position || '-'}</td>
              <td>{user.department || '-'}</td>
              <td>{user.role || '-'}</td>
              <td>{
                user.created_at
                  ? new Date(user.created_at).toLocaleDateString()
                  : '-'
              }</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default UserManager;

