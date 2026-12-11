import {beforeEach, describe, expect, it, vi} from "vitest";
import {render, screen} from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import AuthProvider from "./auth.jsx";
import {useAuth} from "./useAuth.js";
import {login as loginRequest} from "../services/auth.js";

vi.mock("../services/auth.js", () => ({
    login: vi.fn(),
}));

const AuthState = () => {
    const {user, token, login} = useAuth();

    return (
        <>
            <button onClick={() => login("test@example.com", "password")}>Login</button>
            <div>{user?.email}</div>
            <div>{token}</div>
        </>
    );
};

beforeEach(() => {
    loginRequest.mockResolvedValue({
        token: "access-token",
        user: {email: "test@example.com"},
    });
});

describe("AuthProvider", () => {
    it("stores the authenticated user and token in context", async () => {
        const user = userEvent.setup();
        render(
            <AuthProvider>
                <AuthState/>
            </AuthProvider>,
        );

        await user.click(screen.getByRole("button", {name: "Login"}));

        expect(await screen.findByText("test@example.com")).toBeInTheDocument();
        expect(screen.getByText("access-token")).toBeInTheDocument();
    });
});
