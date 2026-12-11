import {describe, expect, it, vi} from "vitest";
import {fireEvent, render, screen} from "@testing-library/react";

import App from "./App.jsx";
import {login} from "./services/auth.js";
import {getProjects} from "./services/projects.js";
import {getProfile, updateProfile} from "./services/profile.js";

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

vi.mock("./services/profile.js", () => ({
    getProfile: vi.fn(),
    getProfileApiErrorMessage: (error) => error.message,
    updateProfile: vi.fn(),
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

    it("opens and updates the authenticated user's profile", async () => {
        const profile = {
            id: 8,
            email: "analyst@example.com",
            first_name: "Анна",
            middle_name: "Ивановна",
            last_name: "Иванова",
            role: {id: 2, name: "Аналитик", slug: "analyst"},
            company: {id: 4, name: "North Distribution"},
        };
        login.mockResolvedValue({
            token: "access-token",
            user: profile,
        });
        getProjects.mockResolvedValue([]);
        getProfile.mockResolvedValue(profile);
        updateProfile.mockResolvedValue({...profile, first_name: "Анна-Мария"});

        render(<App/>);
        fireEvent.change(screen.getByLabelText(/Электронная почта/), {target: {value: "analyst@example.com"}});
        fireEvent.change(screen.getByLabelText(/Пароль/), {target: {value: "safe-password"}});
        fireEvent.click(screen.getByRole("button", {name: "Войти"}));
        await screen.findByRole("heading", {name: "Мои проекты"});

        fireEvent.click(screen.getByRole("link", {name: "Открыть профиль"}));
        expect(await screen.findByRole("heading", {name: "Профиль пользователя"})).toBeInTheDocument();
        expect(await screen.findByText("North Distribution")).toBeInTheDocument();
        expect(getProfile).toHaveBeenCalledWith("access-token");

        fireEvent.click(screen.getByRole("button", {name: "Редактировать профиль"}));
        fireEvent.change(screen.getByLabelText(/Имя/), {target: {value: "Анна-Мария"}});
        fireEvent.click(screen.getByRole("button", {name: "Сохранить"}));

        expect(await screen.findByText("Данные профиля сохранены.")).toBeInTheDocument();
        expect(updateProfile).toHaveBeenCalledWith({
            first_name: "Анна-Мария",
            middle_name: "Ивановна",
            last_name: "Иванова",
            email: "analyst@example.com",
        }, "access-token");
    });
});
