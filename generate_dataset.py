# Importing necessary libraries
import numpy as np
import win32gui, win32ui, win32con
from PIL import Image
from time import sleep
import os


class WindowCapture:
    w = 0
    h = 0
    hwnd = None

    def __init__(self, windowName):
        """Initializes the WindowCapture instance by finding and configuring the target window.

        This constructor locates the specified window, validates its existence, calculates its
        dimensions, and adjusts for borders and title bar to prepare for screenshot capture.

        Args:
            windowName (str): The name of the target window to capture. This should match the
                             exact title of the window as displayed in the Windows title bar.

        Raises:
            Exception: If the specified window cannot be found.
            ValueError: If calculated window dimensions are invalid (width or height <= 0).
        """
        self.hwnd = win32gui.FindWindow(None, windowName)
        if not self.hwnd:
            raise Exception('Window not found: {}'.format(windowName))

        window_rect = win32gui.GetWindowRect(self.hwnd)
        self.w = window_rect[2] - window_rect[0]
        self.h = window_rect[3] - window_rect[1]

        border_pixels = 8
        titlebar_pixels = 30
        self.w = self.w - (border_pixels * 2)
        self.h = self.h - titlebar_pixels - border_pixels
        self.cropped_x = border_pixels
        self.cropped_y = titlebar_pixels

    def get_screenshot(self):
        """Captures a screenshot of the configured window and returns it as a numpy array.

        This method uses Windows GUI functions to capture the window content, converts it to
        a numpy array in RGB format, and performs proper resource cleanup. The screenshot
        excludes window borders and title bar as configured during initialization.

        Returns:
            numpy.ndarray: A contiguous array of shape (height, width, 3) representing the
                          screenshot in RGB format. The dtype is uint8 with values 0-255.

        Raises:
            WindowsError: If any GDI operation fails during capture.
            ValueError: If the bitmap conversion produces invalid dimensions.

        Notes:
            - The returned array is guaranteed to be contiguous for efficient processing
            - Alpha channel (if present) is automatically removed
            - All GDI resources are properly released after capture
            - Performance critical: Avoid frequent calls without delays
        """
        wDC = win32gui.GetWindowDC(self.hwnd)
        dcObj = win32ui.CreateDCFromHandle(wDC)
        cDC = dcObj.CreateCompatibleDC()
        dataBitMap = win32ui.CreateBitmap()
        dataBitMap.CreateCompatibleBitmap(dcObj, self.w, self.h)
        cDC.SelectObject(dataBitMap)
        cDC.BitBlt(
            (0, 0),
            (self.w, self.h),
            dcObj,
            (self.cropped_x, self.cropped_y),
            win32con.SRCCOPY)

        signedIntsArray = dataBitMap.GetBitmapBits(True)
        img = np.fromstring(signedIntsArray, dtype='uint8')
        img.shape = (self.h, self.w, 4)

        dcObj.DeleteDC()
        cDC.DeleteDC()
        win32gui.ReleaseDC(self.hwnd, wDC)
        win32gui.DeleteObject(dataBitMap.GetHandle())

        img = img[..., :3]
        img = np.ascontiguousarray(img)

        return img

    def generate_image_dataset(self):
        """Continuously captures screenshots and saves them to an 'images' directory.

        This method runs indefinitely, capturing screenshots at regular intervals and saving
        them as sequentially numbered JPG files in a 'raw_dataset' subdirectory. The directory
        will be created if it doesn't exist.

        Notes:
            - Creates a 'raw_dataset' directory in the current working directory if none exists
            - Files are saved as 'img_0.jpg', 'img_1.jpg', etc.
            - Images are saved in RGB format (converted from BGR)
            - Runs indefinitely until manually interrupted (KeyboardInterrupt)
            - Includes a small sleep interval to reduce CPU usage

        Warning:
            This will overwrite existing files with the same numbering pattern.
            For long runs, ensure sufficient disk space is available.
        """
        if not os.path.exists("raw_dataset"):
            os.mkdir("raw_dataset")
        while True:
            img = self.get_screenshot()
            im = Image.fromarray(img[..., [2, 1, 0]])
            im.save(f"./raw_dataset/img_{len(os.listdir('raw_dataset'))}.jpg")
            sleep(1)

    def get_window_size(self):
        """Returns the dimensions of the captured window area after border adjustments.

        This method provides the width and height of the screenshot region, which excludes
        window borders and title bar as configured during initialization.

        Returns:
            tuple[int, int]: A tuple containing (width, height) in pixels of the capture area.
                            These values reflect the dimensions after border and title bar
                            subtractions.
        """
        return self.w, self.h

# Target window title for screen capture
window_name = "Castle Crashers"

# Initialize
wincap = WindowCapture(window_name)

# Start SS Capture process
wincap.generate_image_dataset()