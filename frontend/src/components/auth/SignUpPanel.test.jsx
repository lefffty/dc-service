import {beforeEach, describe, expect, it, vi} from "vitest";
import {fireEvent, render, screen, waitFor} from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import SignUpPanel from "./SignUpPanel.jsx";
import {getRegistrationOptions, register} from "../../services/auth.js";

vi.mock("../../services/auth.js", () => ({
    getApiErrorMessage: (error) => error.message,
    getRegistrationOptions: vi.fn(),
    login: vi.fn(),
    register: vi.fn(),
}));

beforeEach(() => {
    getRegistrationOptions.mockResolvedValue({
        roles: [
            {id: 1, name: "Platform Administrator", slug: "admin"},
            {id: 2, name: "Аналитик", slug: "analyst"},
        ],
        companies: [{id: 3, name: "North Distribution"}],
    });
    register.mockResolvedValue({});
});

describe("SignUpPanel", () => {
    it("submits selected role and company IDs with registration data", async () => {
        const user = userEvent.setup();
        const onRegistered = vi.fn();
        render(<SignUpPanel value={1} onRegistered={onRegistered}/>);

        const getInput = (testId) => screen.getByTestId(testId).querySelector("input");
        await waitFor(() => expect(screen.getByTestId("submit-btn")).toBeEnabled());
        fireEvent.change(getInput("email-input"), {target: {value: "new@example.com"}});
        fireEvent.change(getInput("surname-input"), {target: {value: "Иванов"}});
        fireEvent.change(getInput("name-input"), {target: {value: "Иван"}});
        fireEvent.change(getInput("middlename-input"), {target: {value: "Иванович"}});
        fireEvent.change(getInput("password-input"), {target: {value: "password"}});

        await user.click(screen.getByRole("combobox", {name: /Роль/}));
        expect(screen.queryByRole("option", {name: "Platform Administrator"})).not.toBeInTheDocument();
        await user.click(screen.getByRole("option", {name: "Аналитик"}));
        await user.click(screen.getByRole("combobox", {name: /Компания/}));
        await user.click(screen.getByRole("option", {name: "North Distribution"}));
        await user.click(screen.getByTestId("submit-btn"));

        await waitFor(() => {
            expect(register).toHaveBeenCalledWith({
                email: "new@example.com",
                password: "password",
                first_name: "Иван",
                middle_name: "Иванович",
                last_name: "Иванов",
                role_id: 2,
                company_id: 3,
            });
        });
        expect(onRegistered).toHaveBeenCalledTimes(1);
    });
});
