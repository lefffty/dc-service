import axios from "axios";

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || "/api",
});

export const login = async (email, password) => {
    const formData = new URLSearchParams();
    formData.set("username", email);
    formData.set("password", password);

    const {data: tokenData} = await api.post("/auth/login", formData);
    const {data: user} = await api.get("/profile/", {
        headers: {Authorization: `Bearer ${tokenData.access_token}`},
    });

    return {token: tokenData.access_token, user};
};

export const logout = async (token) => {
    if (!token) {
        return;
    }
    await api.post("/auth/logout", null, {
        headers: {Authorization: `Bearer ${token}`},
    });
};

export const register = async (userData) => {
    const {data} = await api.post("/auth/signup", userData);
    return data;
};

export const getRegistrationOptions = async () => {
    const [rolesResponse, companiesResponse] = await Promise.all([
        api.get("/role/"),
        api.get("/company/"),
    ]);

    return {
        roles: rolesResponse.data,
        companies: companiesResponse.data,
    };
};

export const getApiErrorMessage = (error) => {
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
