import {describe, expect, it, vi} from "vitest";
import {fireEvent, render, screen, waitFor} from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import AuthPage from "../../pages/AuthPage.jsx";
import AuthProvider from "../../contexts/auth.jsx";

vi.mock("../../services/auth.js", () => ({
    getApiErrorMessage: (error) => error.message,
    getRegistrationOptions: vi.fn().mockResolvedValue({
        roles: [{id: 2, name: "Аналитик", slug: "analyst"}],
        companies: [{id: 3, name: "North Distribution"}],
    }),
    login: vi.fn(),
    register: vi.fn(),
}));

describe("AuthForm", () => {
    it("switches between login and registration forms", async () => {
        const user = userEvent.setup();
        render(<AuthProvider><AuthPage/></AuthProvider>);

        expect(screen.getByTestId("form-header")).toBeInTheDocument();
        expect(screen.getByTestId("email-input")).toBeInTheDocument();

        await user.click(screen.getByRole("tab", {name: "Регистрация"}));

        expect(screen.getByRole("heading", {name: "Создание аккаунта"})).toBeInTheDocument();
        expect(screen.getByTestId("role-input")).toBeInTheDocument();
        expect(screen.getByTestId("company-input")).toBeInTheDocument();
    });

    it("prefills login credentials after successful registration", async () => {
        const user = userEvent.setup();
        render(<AuthProvider><AuthPage/></AuthProvider>);
        await user.click(screen.getByRole("tab", {name: "Регистрация"}));

        const input = (testId) => screen.getByTestId(testId).querySelector("input");
        await waitFor(() => expect(screen.getByTestId("submit-btn")).toBeEnabled());
        fireEvent.change(input("email-input"), {target: {value: "new@example.com"}});
        fireEvent.change(input("password-input"), {target: {value: "new-password"}});
        fireEvent.change(input("surname-input"), {target: {value: "Иванов"}});
        fireEvent.change(input("name-input"), {target: {value: "Иван"}});
        fireEvent.change(input("middlename-input"), {target: {value: "Иванович"}});
        await user.click(screen.getByRole("combobox", {name: /Роль/}));
        await user.click(screen.getByRole("option", {name: "Аналитик"}));
        await user.click(screen.getByRole("combobox", {name: /Компания/}));
        await user.click(screen.getByRole("option", {name: "North Distribution"}));
        await user.click(screen.getByTestId("submit-btn"));

        await waitFor(() => expect(screen.getByRole("tab", {name: "Вход"})).toHaveAttribute("aria-selected", "true"));
        expect(input("email-input")).toHaveValue("new@example.com");
        expect(input("password-input")).toHaveValue("new-password");
    });
});