import { get, post, put } from './axios_instances.js'

const SVC = 'employees'

export const listEmployees = (params) => get(SVC, '/', params)
export const getEmployee = (id) => get(SVC, `/${id}`)
export const createEmployee = (data) => post(SVC, '/', data)
export const updateEmployee = (id, data) => put(SVC, `/${id}`, data)
export const getDepartments = () => get(SVC, '/departments')
