import axios from "axios";

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || "/api",
});

const authConfig = (token) => ({
    headers: {Authorization: `Bearer ${token}`},
});

export const getProfile = async (token) => {
    const {data} = await api.get("/profile/", authConfig(token));
    return data;
};

export const updateProfile = async (profileData, token) => {
    const {data} = await api.patch("/profile/update", profileData, authConfig(token));
    return data;
};

export const getProfileApiErrorMessage = (error) => {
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
