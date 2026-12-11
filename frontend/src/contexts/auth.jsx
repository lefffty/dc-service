import {useCallback, useState} from "react";
import {login as loginRequest, logout as logoutRequest} from "../services/auth.js";
import {AuthContext} from "./authContext.js";

export const AuthProvider = ({children}) => {
    const [user, setUser] = useState(null);
    const [token, setToken] = useState(null);

    const login = async (email, password) => {
        const authData = await loginRequest(email, password);
        setToken(authData.token);
        setUser(authData.user);
    };

    const logout = async () => {
        try {
            await logoutRequest(token);
        } finally {
            setToken(null);
            setUser(null);
        }
    };

    const updateUser = useCallback((updatedUser) => {
        setUser(updatedUser);
    }, []);

    return (
        <AuthContext.Provider value={{user, token, login, logout, updateUser}}>
            {children}
        </AuthContext.Provider>
    )
}

export default AuthProvider;
