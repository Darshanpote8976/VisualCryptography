import cv2
import numpy as np
import tkinter as tk
from tkinter import Tk, Button, Label, filedialog, Canvas, Frame, messagebox
from PIL import Image, ImageTk
import os

share_count = 0


def read_image(file_path):
    """Read the image in grayscale."""
    return cv2.imread(file_path, cv2.IMREAD_GRAYSCALE)


def generate_shares(image):
    """Generate two random shares using XOR operation."""
    share1 = np.random.randint(0, 255, size=image.shape, dtype=np.uint8)
    share2 = cv2.bitwise_xor(image, share1)
    return share1, share2


def save_shares(share1, share2):
    """Save generated shares with sequential naming in 'Generated_Shares' folder."""
    global share_count

    folder_path = "Generated_Shares"
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)

    share_count += 1
    cv2.imwrite(os.path.join(folder_path, f"share{share_count}.png"), share1)

    share_count += 1
    cv2.imwrite(os.path.join(folder_path, f"share{share_count}.png"), share2)


def reconstruct_image(share1, share2):
    """XOR the two shares to reconstruct the original image."""
    return cv2.bitwise_xor(share1, share2)


def select_image():
    """Select and process an image for encryption."""
    file_path = filedialog.askopenfilename(filetypes=[("Image Files", ".png;.jpg;*.jpeg")])
    if file_path:
        display_image(file_path, original_canvas, "Original Image")
        process_image(file_path)


def process_image(file_path):
    """Generate and save shares from the selected image."""
    image = read_image(file_path)
    share1, share2 = generate_shares(image)
    save_shares(share1, share2)
    messagebox.showinfo("Shares Generated", "Shares have been securely generated and saved.")


def select_shares_for_decryption():
    """Select two shares and display the reconstructed image on a new canvas."""
    share1_path = filedialog.askopenfilename(title="Select Share 1", filetypes=[("Image Files", ".png;.jpg;*.jpeg")])
    share2_path = filedialog.askopenfilename(title="Select Share 2", filetypes=[("Image Files", ".png;.jpg;*.jpeg")])

    if share1_path and share2_path:
        share1 = read_image(share1_path)
        share2 = read_image(share2_path)
        reconstructed_image = reconstruct_image(share1, share2)
        cv2.imwrite("reconstructed_image.png", reconstructed_image)
        display_image("reconstructed_image.png", decrypted_canvas, "Reconstructed Image")


def calculate_metrics(share1_path, decrypted_path):
    """Calculate and display parameter analysis metrics."""
    share1 = read_image(share1_path)
    decrypted = read_image(decrypted_path)

    if share1 is None or decrypted is None:
        messagebox.showerror("Error", "One or both images could not be loaded.")
        return

    print("Shapes:", share1.shape, decrypted.shape)  # Check if shapes match
    print("Data types:", share1.dtype, decrypted.dtype)  # Check data types

    if share1.shape != decrypted.shape:
        messagebox.showerror("Error", "Images have different dimensions.")
        return

    mse = np.mean((share1 - decrypted) ** 2)
    print("MSE:", mse)  # Debug MSE calculation

    psnr = 20 * np.log10(255.0 / np.sqrt(mse)) if mse != 0 else float('inf')
    print("PSNR:", psnr)  # Debug PSNR calculation

    pixel_expansion = decrypted.size / share1.size
    contrast = np.max(decrypted) / (np.min(decrypted) + 1e-7)

    messagebox.showinfo(
        "Analysis Metrics",
        f"Pixel Expansion: {pixel_expansion:.2f}\n"
        f"MSE: {mse:.2f}\n"
        f"PSNR: {psnr:.2f} dB\n"
        f"Contrast: {contrast:.2f}"
    )



def display_image(image_path, canvas, title):
    """Display the image with zoom and scrolling on the specified canvas."""
    img = Image.open(image_path).resize((300, 300))
    img_tk = ImageTk.PhotoImage(img)

    frame = Frame(canvas)
    canvas.create_window((0, 0), window=frame, anchor="nw")

    label = Label(frame, image=img_tk, text=title, compound="top")
    label.image = img_tk
    label.pack()

    frame.update_idletasks()
    canvas.config(scrollregion=canvas.bbox("all"))

    def zoom(event):
        nonlocal img
        if event.delta > 0:
            img = img.resize((int(img.width * 1.1), int(img.height * 1.1)))
        else:
            img = img.resize((int(img.width * 0.9), int(img.height * 0.9)))

        img_tk_new = ImageTk.PhotoImage(img)
        label.config(image=img_tk_new)
        label.image = img_tk_new
        frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))

    label.bind("<MouseWheel>", zoom)


if __name__ == "__main__":
    window = Tk()
    window.title("XOR-based (2,2) Visual Cryptography for Medical Images")
    window.geometry("1200x600")

    window.grid_rowconfigure(0, weight=1)
    window.grid_columnconfigure(0, weight=1)
    window.grid_columnconfigure(1, weight=1)

    original_canvas = Canvas(window, bg="white", bd=2, relief="sunken")
    original_canvas.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

    decrypted_canvas = Canvas(window, bg="white", bd=2, relief="sunken")
    decrypted_canvas.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)

    upload_button = Button(window, text="Upload and Process Image", command=select_image)
    upload_button.grid(row=1, column=0, pady=10)

    decrypt_button = Button(window, text="Decrypt Shares", command=select_shares_for_decryption)
    decrypt_button.grid(row=1, column=1, pady=10)

    analysis_button = Button(
        window, text="Analyze Parameters",
        command=lambda: calculate_metrics("Generated_Shares/share1.png", "reconstructed_image.png")
    )
    analysis_button.grid(row=2, column=0, columnspan=2, pady=10)

    window.mainloop()
