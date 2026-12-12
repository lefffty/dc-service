import axios from "axios";

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || "/api",
});

const authConfig = (token) => ({
    headers: {Authorization: `Bearer ${token}`},
});

export const getCriterions = async (token) => {
    const {data} = await api.get("/criterions/", {
        ...authConfig(token),
        params: {limit: 1000},
    });
    return data;
};

export const createCriterion = async (criterion, token) => {
    const {data} = await api.post("/criterions/", criterion, authConfig(token));
    return data;
};

export const updateCriterion = async (criterionId, criterion, token) => {
    const {data} = await api.patch(
        `/criterions/${criterionId}`,
        criterion,
        authConfig(token),
    );
    return data;
};

export const deleteCriterion = async (criterionId, token) => {
    await api.delete(`/criterions/${criterionId}`, authConfig(token));
};

export const getEvaluations = async (token) => {
    const {data} = await api.get("/evaluations/", {
        ...authConfig(token),
        params: {limit: 1000},
    });
    return data;
};

export const createEvaluation = async (evaluation, token) => {
    const {data} = await api.post("/evaluations/", evaluation, authConfig(token));
    return data;
};

export const updateEvaluation = async (evaluationId, evaluation, token) => {
    const {data} = await api.patch(
        `/evaluations/${evaluationId}`,
        evaluation,
        authConfig(token),
    );
    return data;
};

export const deleteEvaluation = async (evaluationId, token) => {
    await api.delete(`/evaluations/${evaluationId}`, authConfig(token));
};

export const getReferenceDataErrorMessage = (error) => {
    const detail = error?.response?.data?.detail;
    if (typeof detail === "string") {
        return detail;
    }
    if (Array.isArray(detail)) {
        return detail.map((item) => item.msg).filter(Boolean).join(". ");
    }
    if (!error?.response) {
        return "Не удалось связаться с сервером. Проверьте подключение и повторите попытку.";
    }
    return "Не удалось выполнить запрос. Попробуйте ещё раз.";
};
