import {describe, expect, it, vi} from "vitest";
import {fireEvent, render, screen} from "@testing-library/react";

import App from "./App.jsx";
import {login} from "./services/auth.js";
import {getProjects} from "./services/projects.js";

vi.mock("./services/auth.js", () => ({
    getApiErrorMessage: (error) => error.message,
    getRegistrationOptions: vi.fn().mockResolvedValue({roles: [], companies: []}),
    login: vi.fn(),
    logout: vi.fn(),
    register: vi.fn(),
}));

vi.mock("./services/projects.js", () => ({
    createProject: vi.fn(),
    deleteProject: vi.fn(),
    getProject: vi.fn(),
    getProjectApiErrorMessage: (error) => error.message,
    getProjects: vi.fn(),
}));

describe("App routing", () => {
    it("redirects to the projects dashboard after login", async () => {
        login.mockResolvedValue({
            token: "access-token",
            user: {
                email: "analyst@example.com",
                first_name: "Анна",
                last_name: "Иванова",
                company: {id: 4, name: "North Distribution"},
            },
        });
        getProjects.mockResolvedValue([]);

        render(<App/>);

        fireEvent.change(screen.getByLabelText(/Электронная почта/), {target: {value: "analyst@example.com"}});
        fireEvent.change(screen.getByLabelText(/Пароль/), {target: {value: "safe-password"}});
        fireEvent.click(screen.getByRole("button", {name: "Войти"}));

        expect(await screen.findByRole("heading", {name: "Мои проекты"})).toBeInTheDocument();
        expect(await screen.findByText("Здесь появятся ваши проекты")).toBeInTheDocument();
        expect(getProjects).toHaveBeenCalledWith(4, "access-token");
    });
});
