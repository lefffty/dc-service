import axios from "axios";

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || "/api",
});

const authConfig = (token) => ({
    headers: {Authorization: `Bearer ${token}`},
});

export const getProjects = async (companyId, token) => {
    const {data} = await api.get(`/projects/company/${companyId}`, authConfig(token));
    return data;
};

export const getProject = async (projectId, token) => {
    const {data} = await api.get(`/projects/${projectId}`, authConfig(token));
    return data;
};

export const createProject = async (projectData, token) => {
    const {data} = await api.post("/projects/", projectData, authConfig(token));
    return data;
};

export const deleteProject = async (projectId, token) => {
    await api.delete(`/projects/${projectId}`, authConfig(token));
};

export const getProjectApiErrorMessage = (error) => {
    const detail = error?.response?.data?.detail;
    if (typeof detail === "string") {
        return detail;
    }
    if (!error?.response) {
        return "Не удалось связаться с сервером. Проверьте подключение и повторите попытку.";
    }
    return "Не удалось выполнить запрос. Попробуйте ещё раз.";
};

export const getProjectSettings = async (projectId, token) => {
    const {data} = await api.get(`/projects/${projectId}/settings`, authConfig(token));
    return data;
};

export const getWeightOptions = async (token) => {
    const {data} = await api.get("/evaluations/", authConfig(token));
    return data;
};

export const updateProjectSettings = async (projectId, items, token) => {
    const {data} = await api.put(
        `/projects/${projectId}/weights`,
        {items},
        authConfig(token),
    );
    return data;
};

export const getProjectAlternatives = async (projectId, token) => {
    const {data} = await api.get(`/projects/${projectId}/alternatives`, authConfig(token));
    return data;
};

export const addProjectAlternative = async (projectId, alternativeId, token) => {
    const {data} = await api.post(
        `/projects/${projectId}/alternatives/${alternativeId}/add`,
        null,
        authConfig(token),
    );
    return data;
};

export const getProjectMatrix = async (projectId, token) => {
    const {data} = await api.get(`/projects/${projectId}/matrix`, authConfig(token));
    return data;
};

export const updateProjectMatrix = async (projectId, items, token) => {
    const {data} = await api.put(
        `/projects/${projectId}/matrix`,
        {items},
        authConfig(token),
    );
    return data;
};

export const createAlternative = async (alternative, token) => {
    const {data} = await api.post("/alternatives/", alternative, authConfig(token));
    return data;
};

export const calculateProject = async (projectId, token) => {
    const {data} = await api.post(`/calculation/${projectId}/evaluate`, null, authConfig(token));
    return data;
};
