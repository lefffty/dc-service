import {beforeEach, describe, it, expect, vi} from "vitest";
import {render, screen} from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import LogInPanel from "./LogInPanel.jsx";
import AuthProvider from "../../contexts/auth.jsx";
import {login as loginRequest} from "../../services/auth.js";

vi.mock("../../services/auth.js", () => ({
    getApiErrorMessage: (error) => error.message,
    getRegistrationOptions: vi.fn().mockResolvedValue({roles: [], companies: []}),
    login: vi.fn(),
    register: vi.fn(),
}));

const renderPanel = () => render(
    <AuthProvider>
        <LogInPanel value={0}/>
    </AuthProvider>,
);

beforeEach(() => {
    loginRequest.mockResolvedValue({
        token: "test-token",
        user: {email: "test@example.com"},
    });
});

describe("LogInPanel component", () => {
    it("should render all form fields", () => {
        renderPanel();

        expect(screen.getByTestId("form-header")).toBeInTheDocument();
        expect(screen.getByTestId("email-input")).toBeInTheDocument();
        expect(screen.getByTestId("password-input")).toBeInTheDocument();
        expect(screen.getByTestId("submit-btn")).toBeInTheDocument();
    });

    it('should render circular progress component if submit button was clicked', async () => {
        loginRequest.mockReturnValue(new Promise(() => {}));
        renderPanel();

        const user = userEvent.setup();

        const emailInput = screen.getByLabelText(/Электронная почта/);
        const passwordInput = screen.getByLabelText(/Пароль/);

        await user.type(emailInput, "test@example.com");
        await user.type(passwordInput, "password");

        const submitBtn = screen.getByTestId("submit-btn");
        await user.click(submitBtn);

        expect(screen.queryByTestId("circular-progress")).toBeInTheDocument();

        expect(screen.queryByText("Войти")).not.toBeInTheDocument();
    });

    it("disables the submit button while loading", async () => {
        loginRequest.mockReturnValue(new Promise(() => {}));
        renderPanel();
        const user = userEvent.setup();

        await user.type(screen.getByLabelText(/Электронная почта/), "test@example.com");
        await user.type(screen.getByLabelText(/Пароль/), "password");
        const submitBtn = screen.getByTestId("submit-btn");
        await user.click(submitBtn);

        expect(submitBtn).toBeDisabled();
    });

    it("shows a backend authentication error", async () => {
        loginRequest.mockRejectedValue(new Error("Неверный пароль"));
        renderPanel();
        const user = userEvent.setup();

        await user.type(screen.getByLabelText(/Электронная почта/), "test@example.com");
        await user.type(screen.getByLabelText(/Пароль/), "wrong-password");
        await user.click(screen.getByTestId("submit-btn"));

        expect(await screen.findByRole("alert")).toHaveTextContent("Неверный пароль");
    });
});